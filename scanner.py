#!/usr/bin/env python3
"""Value Betting scanner: Pinnacle (sharp) vs. other bookmakers, alerts via Telegram."""
from __future__ import annotations

import html
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

API = "https://api.the-odds-api.com/v4"
log = logging.getLogger("scanner")


def env_float(name: str, default: float) -> float:
    return float(os.getenv(name) or default)


DEFAULT_SPORTS = ("soccer_epl,soccer_spain_la_liga,soccer_germany_bundesliga,soccer_italy_serie_a,"
                  "soccer_france_ligue_one,soccer_uefa_champs_league,soccer_uefa_europa_league,"
                  "soccer_netherlands_eredivisie,soccer_portugal_primeira_liga,soccer_efl_champ,"
                  "soccer_turkey_super_league,soccer_brazil_campeonato,basketball_nba")

CFG = {
    "regions": os.getenv("REGIONS") or "eu",
    "markets": os.getenv("MARKETS") or "h2h",
    "sports": os.getenv("SPORTS") or DEFAULT_SPORTS,  # "all" or comma list of sport keys
    "max_sports": int(os.getenv("MAX_SPORTS") or 2),
    "daily_budget": env_float("DAILY_CREDIT_BUDGET", 30),  # free plan: 500/month ~ 16/day avg,
    "min_value": env_float("MIN_VALUE", 0.03),
    "kelly_fraction": env_float("KELLY_FRACTION", 0.25),
    "bankroll": env_float("BANKROLL", 1000),
    "max_stake_pct": env_float("MAX_STAKE_PCT", 0.05),
    "min_odds": env_float("MIN_ODDS", 1.3),
    "max_odds": env_float("MAX_ODDS", 8.0),
    "max_value": env_float("MAX_VALUE", 0.25),  # higher is usually a stale/erroneous line
    "state_file": os.getenv("STATE_FILE") or ".state/seen.json",
    "sharp": "pinnacle",
    "bookmakers": {b.strip().lower() for b in (os.getenv("BOOKMAKERS") or "").split(",") if b.strip()},
    "seen_books": set(),
    # arbitrage: bookmakers to combine (default = BOOKMAKERS filter, or all if empty)
    "arb_books": {b.strip().lower() for b in (os.getenv("ARB_BOOKMAKERS") or os.getenv("BOOKMAKERS") or "").split(",") if b.strip()},
    "tips_min_prob": env_float("TIPS_MIN_PROB", 0.60),
    "tips_min_value": env_float("TIPS_MIN_VALUE", -0.03),  # accept slightly below fair price
    "express_legs": int(os.getenv("EXPRESS_LEGS") or 3),
    "express_stake_pct": env_float("EXPRESS_STAKE_PCT", 0.01),
    "live_sports": int(os.getenv("LIVE_SPORTS") or 6),
    "tips_max": int(os.getenv("TIPS_MAX") or 5),
    "arb_total": env_float("ARB_TOTAL", 100),
    "arb_min": env_float("ARB_MIN_PROFIT", 0.005),
    "arb_max": env_float("ARB_MAX_PROFIT", 0.10),  # larger is usually an error/stale line
}


# ---------------------------------------------------------------- math
def remove_vig(odds: list[float]) -> list[float]:
    """Proportional de-vig: implied probs normalised to sum to 1."""
    implied = [1 / o for o in odds]
    total = sum(implied)
    return [p / total for p in implied]


def edge(true_p: float, odds: float) -> float:
    """Expected value per 1 unit staked."""
    return true_p * odds - 1


def kelly_stake(true_p: float, odds: float, bankroll: float, fraction: float, cap_pct: float) -> float:
    b = odds - 1
    if b <= 0:
        return 0.0
    f = (true_p * odds - 1) / b
    if f <= 0:
        return 0.0
    return round(bankroll * min(f * fraction, cap_pct), 2)


# ---------------------------------------------------------------- API
USED = {"credits": 0, "left": "?"}


def api_get(path: str, **params):
    params["apiKey"] = os.environ["ODDS_API_KEY"]
    r = requests.get(f"{API}{path}", params=params, timeout=30)
    r.raise_for_status()
    USED["credits"] += int(r.headers.get("x-requests-last") or 0)
    USED["left"] = r.headers.get("x-requests-remaining") or USED["left"]
    log.info("%s -> credits remaining: %s", path, r.headers.get("x-requests-remaining"))
    return r.json()


def list_sports() -> list[str]:
    if CFG["sports"] == "all":
        sports = api_get("/sports")
        keys = [s["key"] for s in sports if s.get("active") and not s.get("has_outrights")]
    else:
        keys = [s.strip() for s in CFG["sports"].split(",") if s.strip()]
        try:  # /sports is free: keep only leagues that are in season
            active = {x["key"] for x in api_get("/sports") if x.get("active")}
            keys = [k for k in keys if k in active] or keys
        except requests.RequestException:
            pass
    # rotate through the pool so every sport gets scanned over the day
    n, now = (CFG["live_sports"] if os.getenv("MODE") in ("live", "tipslive", "express") else CFG["max_sports"]), datetime.now(timezone.utc)
    start = ((now.hour * 4 + now.minute // 15) * n) % len(keys)
    return [keys[(start + i) % len(keys)] for i in range(min(n, len(keys)))]


def fetch_odds(sport: str) -> list[dict]:
    try:
        return api_get(
            f"/sports/{sport}/odds",
            regions=CFG["regions"], markets=CFG["markets"], oddsFormat="decimal",
        )
    except requests.HTTPError as e:
        log.warning("skip %s: %s", sport, e)
        return []


# ---------------------------------------------------------------- logic
def find_values(events: list[dict]) -> list[dict]:
    now = datetime.now(timezone.utc)
    found = []
    for ev in events:
        start = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        books = {b["key"]: b for b in ev.get("bookmakers", [])}
        sharp = books.get(CFG["sharp"])
        if not sharp:
            continue
        live = start <= now
        for mkt in sharp["markets"]:
            outs = mkt["outcomes"]
            if len(outs) < 2:
                continue
            true = {(o["name"], o.get("point")): p
                    for o, p in zip(outs, remove_vig([o["price"] for o in outs]))}
            for key, book in books.items():
                CFG["seen_books"].add(key)
                if key == CFG["sharp"]:
                    continue
                if CFG["bookmakers"] and key not in CFG["bookmakers"]:
                    continue
                bm = next((m for m in book["markets"] if m["key"] == mkt["key"]), None)
                if not bm:
                    continue
                for o in bm["outcomes"]:
                    k = (o["name"], o.get("point"))
                    if k not in true:
                        continue
                    price, p = o["price"], true[k]
                    v = edge(p, price)
                    if not (CFG["min_value"] <= v <= CFG["max_value"]):
                        continue
                    if not (CFG["min_odds"] <= price <= CFG["max_odds"]):
                        continue
                    stake = kelly_stake(p, price, CFG["bankroll"], CFG["kelly_fraction"], CFG["max_stake_pct"])
                    if stake <= 0:
                        continue
                    found.append({
                        "id": f"{ev['id']}|{mkt['key']}|{k[0]}|{k[1]}|{key}",
                        "sport": ev["sport_title"], "match": f"{ev['home_team']} vs {ev['away_team']}",
                        "start": start, "live": live, "market": mkt["key"],
                        "pick": o["name"] + (f" {o['point']:+g}" if o.get("point") is not None else ""),
                        "book": book["title"], "odds": price,
                        "pinnacle_odds": next(x["price"] for x in outs if (x["name"], x.get("point")) == k),
                        "true_p": p, "value": v, "stake": stake,
                    })
    return sorted(found, key=lambda x: -x["value"])


def find_tips(events: list[dict], live: bool = False) -> list[dict]:
    """Most probable outcome per match (Pinnacle de-vigged) with the best allowed bookmaker price."""
    now = datetime.now(timezone.utc)
    tips = []
    for ev in events:
        start = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        if (start <= now) != live:
            continue
        books = {b["key"]: b for b in ev.get("bookmakers", [])}
        sharp = books.get(CFG["sharp"])
        mkt = sharp and next((m for m in sharp["markets"] if m["key"] == "h2h"), None)
        if not mkt or len(mkt["outcomes"]) < 2:
            continue
        probs = remove_vig([o["price"] for o in mkt["outcomes"]])
        name, p = max(zip((o["name"] for o in mkt["outcomes"]), probs), key=lambda x: x[1])
        if p < CFG["tips_min_prob"]:
            continue
        best = None
        for key, book in books.items():
            if key == CFG["sharp"] or (CFG["bookmakers"] and key not in CFG["bookmakers"]):
                continue
            bm = next((m for m in book["markets"] if m["key"] == "h2h"), None)
            for o in (bm["outcomes"] if bm else []):
                if o["name"] == name and (best is None or o["price"] > best[1]):
                    best = (book["title"], o["price"])
        if not best or best[1] < CFG["min_odds"] or edge(p, best[1]) < CFG["tips_min_value"]:
            continue
        tips.append({"id": f"tip|{ev['id']}|{name}", "sport": ev["sport_title"],
                     "match": f"{ev['home_team']} vs {ev['away_team']}", "start": start, "live": live, "pick": name,
                     "book": best[0], "odds": best[1], "true_p": p, "value": edge(p, best[1])})
    return sorted(tips, key=lambda x: -x["true_p"])


def format_tip(t: dict) -> str:
    e = html.escape
    return (f"🎯 <b>TIP: {e(t['pick'])} to win</b>\n🏆 {e(t['sport'])}\n⚽ <b>{e(t['match'])}</b>\n"
            f"🕒 {'🔴 LIVE' if t.get('live') else t['start'].strftime('%d.%m %H:%M UTC')}\n\n"
            f"📊 Win chance (Pinnacle): <b>{t['true_p']*100:.0f}%</b>\n"
            f"🏦 {e(t['book'])}: <b>{t['odds']:.2f}</b> (value {t['value']*100:+.1f}%)\n"
            f"⚠️ Not a guarantee: ~{(1-t['true_p'])*100:.0f}% of such picks lose.")


def build_express(tips: list[dict]) -> dict | None:
    """Accumulator of the most probable live picks from different matches."""
    legs, seen = [], set()
    for t in sorted(tips, key=lambda x: -x["true_p"]):
        if t["match"] in seen:
            continue
        legs.append(t)
        seen.add(t["match"])
        if len(legs) == CFG["express_legs"]:
            break
    if len(legs) < 2:
        return None
    odds, prob = 1.0, 1.0
    for t in legs:
        odds *= t["odds"]
        prob *= t["true_p"]
    return {"id": "exp|" + "|".join(t["id"] + f":{t['odds']}" for t in legs), "legs": legs, "odds": odds,
            "prob": prob, "value": prob * odds - 1, "stake": round(CFG["bankroll"] * CFG["express_stake_pct"], 2)}


def format_express(x: dict) -> str:
    e = html.escape
    lines = "\n".join(f"{i}. <b>{e(t['pick'])}</b> ({e(t['match'])}) @ {e(t['book'])} <b>{t['odds']:.2f}</b> · {t['true_p']*100:.0f}%"
                      for i, t in enumerate(x["legs"], 1))
    return (f"🚀 <b>LIVE EXPRESS ({len(x['legs'])} legs)</b>\n\n{lines}\n\n"
            f"📈 Total odds: <b>{x['odds']:.2f}</b>\n📊 Win chance: <b>{x['prob']*100:.0f}%</b> (value {x['value']*100:+.1f}%)\n"
            f"💵 Suggested stake: <b>{x['stake']:.2f}</b>\n"
            f"⚠️ Every leg must win; ~{(1-x['prob'])*100:.0f}% of such expresses lose. Check odds on the site first.")


def find_arbs(events: list[dict]) -> list[dict]:
    """Surebets: best odds per outcome across bookmakers with sum(1/odds) < 1."""
    found = []
    for ev in events:
        start = datetime.fromisoformat(ev["commence_time"].replace("Z", "+00:00"))
        if start <= datetime.now(timezone.utc):
            continue
        groups: dict = {}  # (market, point) -> {book_title: {name: price}}
        for book in ev.get("bookmakers", []):
            if CFG["arb_books"] and book["key"] not in CFG["arb_books"]:
                continue
            for m in book["markets"]:
                if m["key"] not in ("h2h", "totals"):
                    continue
                by_point: dict = {}
                for o in m["outcomes"]:
                    pt = o.get("point") if m["key"] == "totals" else None
                    by_point.setdefault(pt, {})[o["name"]] = o["price"]
                for pt, outs in by_point.items():
                    groups.setdefault((m["key"], pt), {})[book["title"]] = outs
        for (mk, pt), books in groups.items():
            sizes = [len(o) for o in books.values()]
            if len(books) < 2 or len(set(sizes)) != 1 or sizes[0] < 2:
                continue
            best = {}
            for title, outs in books.items():
                for name, price in outs.items():
                    if name not in best or price > best[name][1]:
                        best[name] = (title, price)
            if len(best) != sizes[0]:
                continue
            inv = sum(1 / p for _, p in best.values())
            profit = 1 / inv - 1
            if not (CFG["arb_min"] <= profit <= CFG["arb_max"]):
                continue
            legs = [{"pick": n + (f" {pt:g}" if pt is not None else ""), "book": t, "odds": p,
                     "stake": round(CFG["arb_total"] * (1 / p) / inv, 2)} for n, (t, p) in best.items()]
            found.append({
                "id": f"arb|{ev['id']}|{mk}|{pt}|" + "|".join(f"{l['book']}:{l['odds']}" for l in legs),
                "sport": ev["sport_title"], "match": f"{ev['home_team']} vs {ev['away_team']}",
                "start": start, "market": mk, "profit": profit, "legs": legs,
                "payout": round(CFG["arb_total"] / inv, 2),
            })
    return sorted(found, key=lambda x: -x["profit"])


def format_arb(a: dict) -> str:
    e = html.escape
    lines = "\n".join(f"🎯 <b>{e(l['pick'])}</b> @ {e(l['book'])}: <b>{l['odds']:.2f}</b> → stake <b>{l['stake']:.2f}</b>"
                      for l in a["legs"])
    return (f"🔁 <b>SUREBET (вилка) +{a['profit']*100:.2f}%</b>\n🏆 {e(a['sport'])}\n"
            f"⚽ <b>{e(a['match'])}</b>\n🕒 {a['start'].strftime('%d.%m %H:%M UTC')} ({e(a['market'])})\n\n"
            f"{lines}\n\n💵 Total {CFG['arb_total']:.0f} → guaranteed payout {a['payout']:.2f}")


# ---------------------------------------------------------------- telegram
def format_alert(b: dict) -> str:
    e = html.escape
    when = "🔴 LIVE" if b["live"] else b["start"].strftime("%d.%m %H:%M UTC")
    return (
        f"💰 <b>VALUE BET +{b['value']*100:.1f}%</b>\n"
        f"🏆 {e(b['sport'])}\n"
        f"⚽ <b>{e(b['match'])}</b>\n"
        f"🕒 {when}\n\n"
        f"🎯 Pick: <b>{e(b['pick'])}</b> ({e(b['market'])})\n"
        f"🏦 {e(b['book'])}: <b>{b['odds']:.2f}</b>\n"
        f"📌 Pinnacle: {b['pinnacle_odds']:.2f} → fair {1/b['true_p']:.2f} "
        f"(true prob {b['true_p']*100:.1f}%)\n\n"
        f"💵 Stake (¼ Kelly): <b>{b['stake']:.2f}</b> of bankroll {CFG['bankroll']:.0f}"
    )


def send_telegram(text: str) -> None:
    r = requests.post(
        f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage",
        json={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": text,
              "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=30,
    )
    r.raise_for_status()


# ---------------------------------------------------------------- bot buttons
MODES = {"all": "🌐 All", "live": "🔴 Live only", "pre": "📅 Pre-match only", "tips": "🎯 Tips", "tipslive": "🔴🎯 Tips live", "express": "🔴🚀 Live express"}


def tg(method: str, **payload):
    r = requests.post(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{method}",
                      json=payload, timeout=30)
    r.raise_for_status()
    return r.json()["result"]


def menu(mode: str) -> None:
    kb = [[{"text": ("✅ " if k == mode else "") + v, "callback_data": f"mode:{k}"}] for k, v in MODES.items()]
    tg("sendMessage", chat_id=os.environ["TELEGRAM_CHAT_ID"],
       text=f"Mode: <b>{MODES[mode]}</b>\nTap to change (applied at the next scan, ≤15 min).",
       parse_mode="HTML", reply_markup={"inline_keyboard": kb})


def process_updates(state: dict) -> None:
    """Handle button presses / /start sent to the bot since the last run."""
    chat = str(os.environ["TELEGRAM_CHAT_ID"])
    try:
        updates = tg("getUpdates", offset=state.get("_offset", 0), timeout=0, allowed_updates=["message", "callback_query"])
    except requests.RequestException as e:
        log.warning("getUpdates failed: %s", e)
        return
    show = False
    for u in updates:
        state["_offset"] = u["update_id"] + 1
        cb, msg = u.get("callback_query"), u.get("message")
        if cb and str(cb["message"]["chat"]["id"]) == chat and cb.get("data", "").startswith("mode:"):
            m = cb["data"][5:]
            if m in MODES:
                state["_mode"] = m
                show = True
            try:
                tg("answerCallbackQuery", callback_query_id=cb["id"], text=f"{MODES.get(m, m)} ✓")
            except requests.RequestException:
                pass
        elif msg and str(msg["chat"]["id"]) == chat:
            show = True
    if show:
        menu(state.get("_mode", "all"))


def mode_ok(b: dict, mode: str) -> bool:
    return mode == "all" or (mode == "live") == bool(b.get("live"))


# ---------------------------------------------------------------- state
def load_state() -> dict:
    p = Path(CFG["state_file"])
    try:
        data = json.loads(p.read_text())
    except (OSError, ValueError):
        return {}
    cutoff = time.time() - 86400
    return {k: t for k, t in data.items() if k.startswith("_") or t > cutoff}


def save_state(state: dict) -> None:
    p = Path(CFG["state_file"])
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state))


# ---------------------------------------------------------------- main
def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    missing = [v for v in ("ODDS_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID") if not os.getenv(v)]
    if missing:
        log.error("Missing env vars: %s", ", ".join(missing))
        return 1
    state = load_state()
    if os.getenv("MODE") in MODES:  # set by the Cloudflare worker buttons
        mode = os.environ["MODE"]
    else:
        process_updates(state)
        mode = state.get("_mode", "all")
    now = datetime.now(timezone.utc)
    bud = state.get("_budget") or {}
    if bud.get("day") != now.strftime("%Y-%m-%d"):
        bud = {"day": now.strftime("%Y-%m-%d"), "used": 0}
    # pace credits evenly over the UTC day so the monthly quota lasts
    # on-demand runs (MODE set by a button) skip pacing and only obey the daily cap
    allowed = CFG["daily_budget"] if os.getenv("MODE") in MODES else CFG["daily_budget"] * (now.hour * 60 + now.minute + 15) / 1440
    if bud["used"] >= max(allowed, 1) or bud["used"] >= CFG["daily_budget"]:
        log.info("Credit pacing: used %s, allowed %.1f -> skip", bud["used"], allowed)
        save_state(state)
        return 0
    sent = 0
    all_tips = []
    scanned = []
    for sport in list_sports():
        if bud["used"] + USED["credits"] >= CFG["daily_budget"]:
            break
        events = fetch_odds(sport)
        scanned.append(sport.split("_", 1)[-1])
        if mode in ("tips", "tipslive", "express"):
            all_tips += find_tips(events, live=(mode != "tips"))
            continue
        for b, fmt in [(x, format_alert) for x in find_values(events) if mode_ok(x, mode)] + (
                [(x, format_arb) for x in find_arbs(events)] if mode != "live" else []):
            if b["id"] in state:
                continue
            send_telegram(fmt(b))
            state[b["id"]] = time.time()
            sent += 1
            time.sleep(1)
    if mode == "express":
        x = build_express(all_tips)
        if x and x["id"] not in state:
            send_telegram(format_express(x))
            state[x["id"]] = time.time()
            sent += 1
        all_tips = []
    for t in sorted(all_tips, key=lambda x: -x["true_p"])[: CFG["tips_max"]]:
        if t["id"] not in state:
            send_telegram(format_tip(t))
            state[t["id"]] = time.time()
            sent += 1
            time.sleep(1)
    if os.getenv("MODE") in MODES and sent == 0:
        send_telegram(f"ℹ️ {MODES[mode]}: nothing found right now "
                      f"(scanned {len(scanned)} leagues: {', '.join(scanned) or '-'}; credits left ≈ {USED['left']}).")
    bud["used"] += USED["credits"]
    state["_budget"] = bud
    save_state(state)
    log.info("Bookmakers seen (use keys in BOOKMAKERS var): %s", ", ".join(sorted(CFG["seen_books"])))
    log.info("Done. Alerts sent: %d", sent)
    return 0


if __name__ == "__main__":
    sys.exit(main())
