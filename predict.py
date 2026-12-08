#!/usr/bin/env python3
"""Poisson ֆուտբոլի մոդել: python3 predict.py LEAGUE "Home" "Away" [o1 oX o2] [bank]
LEAGUE՝ E0 (Premier), SP1 (La Liga), D1, I1, F1 կամ CSV ֆայլի ճանապարհ։
Տվյալներ՝ football-data.co.uk (ինքնաշխատ ներբեռնում)։"""
import sys, csv, io, math, urllib.request, os
SEASON = "2526"

def load(src):
    if os.path.exists(src):
        txt = open(src, encoding="utf-8-sig").read()
    else:
        url = f"https://www.football-data.co.uk/mmz4281/{SEASON}/{src}.csv"
        txt = urllib.request.urlopen(url, timeout=30).read().decode("utf-8-sig")
    rows = []
    for r in csv.DictReader(io.StringIO(txt)):
        try: rows.append((r["HomeTeam"], r["AwayTeam"], int(r["FTHG"]), int(r["FTAG"])))
        except (KeyError, ValueError): pass
    return rows

def strengths(rows, decay=0.97):
    n = len(rows)
    w = [decay ** (n - 1 - i) for i in range(n)]  # նոր խաղերը ավելի կարևոր են
    W = sum(w)
    ah = sum(wi * r[2] for wi, r in zip(w, rows)) / W  # միջին տնային գոլեր
    aa = sum(wi * r[3] for wi, r in zip(w, rows)) / W
    t = {}
    for wi, (h, a, hg, ag) in zip(w, rows):
        for team, gf, ga, home in ((h, hg, ag, 1), (a, ag, hg, 0)):
            d = t.setdefault(team, [0, 0, 0, 0, 0, 0])  # gf_h, ga_h, w_h, gf_a, ga_a, w_a
            i = 0 if home else 3
            d[i] += wi * gf; d[i+1] += wi * ga; d[i+2] += wi
    return ah, aa, t

def pois(k, l): return math.exp(-l) * l**k / math.factorial(k)

def predict(rows, home, away):
    ah, aa, t = strengths(rows)
    if home not in t or away not in t:
        sys.exit("Թիմը չգտնվեց։ Հասանելի՝ " + ", ".join(sorted(t)))
    k = 2.0  # շրջանակում՝ քիչ խաղերի դեպքում դեպի միջինը
    def rate(d, i, avg): return (d[i] + k * avg) / (d[2 if i < 3 else 5] + k)
    hf, hca = rate(t[home], 0, ah), rate(t[home], 1, aa)
    af, aca = rate(t[away], 3, aa), rate(t[away], 4, ah)
    lh = hf / ah * aca / ah * ah
    la = af / aa * hca / aa * aa
    p1 = pX = p2 = 0.0
    for i in range(11):
        for j in range(11):
            p = pois(i, lh) * pois(j, la)
            if i > j: p1 += p
            elif i == j: pX += p
            else: p2 += p
    s = p1 + pX + p2
    return lh, la, [p1/s, pX/s, p2/s]

def main():
    if len(sys.argv) < 4: sys.exit(__doc__)
    src, home, away = sys.argv[1:4]
    odds = [float(x) for x in sys.argv[4:7]] if len(sys.argv) >= 7 else None
    bank = float(sys.argv[7]) if len(sys.argv) >= 8 else 10000
    rows = load(src)
    lh, la, p = predict(rows, home, away)
    print(f"{home} - {away}  (տվյալ՝ {len(rows)} խաղ)")
    print(f"Սպասվող գոլեր: {lh:.2f} - {la:.2f}")
    for name, pr in zip(("1", "X", "2"), p):
        print(f"  {name}: {pr*100:5.1f}%  արդար կոէֆ. {1/pr:.2f}")
    if odds:
        print("\nԸնդդեմ կայքի կոէֆիցիենտների (Kelly x0.25):")
        for name, pr, o in zip(("1", "X", "2"), p, odds):
            ev = pr * o - 1
            stake = max(0, ev / (o - 1)) * 0.25 * bank
            print(f"  {name}: կոէֆ. {o:.2f}  EV {ev*100:+.1f}%  " + (f"VALUE, գումար ~{stake:.0f}" if ev > 0.03 else "—"))
        print("\nԶգուշացում՝ EV<5% հաճախ մոդելի սխալ է, ոչ իրական առավելություն։")

if __name__ == "__main__": main()
