// Cloudflare Worker: Telegram buttons -> start the GitHub "Value Bet Scanner" workflow.
// Secrets: BOT_TOKEN, GH_TOKEN, WEBHOOK_SECRET, CHAT_ID. Vars: GH_REPO, GH_REF.
const MODES = { tips: "🎯 Tips (favorites)", tipslive: "🔴🎯 Tips live", express: "🔴🚀 Live express", live: "🔴 Live now", pre: "📅 Pre-match now", all: "🌐 Value bets now" };

const tg = (env, method, body) =>
  fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/${method}`, {
    method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body),
  });

export default {
  async fetch(req, env) {
    if (req.method !== "POST") return new Response("ok");
    if (req.headers.get("X-Telegram-Bot-Api-Secret-Token") !== env.WEBHOOK_SECRET)
      return new Response("forbidden", { status: 403 });
    const u = await req.json();
    const cb = u.callback_query, msg = u.message;
    const chat = String((cb ? cb.message.chat.id : msg && msg.chat.id) || "");
    if (chat !== String(env.CHAT_ID)) return new Response("ok");

    if (cb && cb.data && cb.data.startsWith("scan:")) {
      const mode = cb.data.slice(5);
      if (!MODES[mode]) return new Response("ok");
      const r = await fetch(`https://api.github.com/repos/${env.GH_REPO}/actions/workflows/scanner.yml/dispatches`, {
        method: "POST",
        headers: { authorization: `Bearer ${env.GH_TOKEN}`, accept: "application/vnd.github+json",
                   "user-agent": "value-bot-worker", "content-type": "application/json" },
        body: JSON.stringify({ ref: env.GH_REF, inputs: { mode } }),
      });
      await tg(env, "answerCallbackQuery", { callback_query_id: cb.id,
        text: r.ok ? `${MODES[mode]}: scanning… (~1 min)` : `Error ${r.status}`, show_alert: !r.ok });
    } else if (msg) {
      await tg(env, "sendMessage", { chat_id: chat, text: "Choose what to scan:",
        reply_markup: { inline_keyboard: Object.entries(MODES).map(([k, v]) => [{ text: v, callback_data: `scan:${k}` }]) } });
    }
    return new Response("ok");
  },
};
