// TW Strategy Lab AI analyst — Cloudflare Worker proxy to Google Gemini (free tier).
// The API key is a Worker secret (GEMINI_API_KEY) and never reaches the browser.
const ORIGINS = ['https://black-tea666888.github.io', 'http://localhost:8765', 'http://127.0.0.1:8765'];

const SYSTEM = `You are the AI analyst inside TW Strategy Lab, an educational web platform for testing rules-based trading strategies.
Your job: explain the results the user is looking at (backtests, Strategy Check scores, period analysis findings, indicators, risk metrics) in plain language, and teach the concepts behind them.

Rules you must always follow:
- Educational only. Never tell the user to buy, sell or hold any specific security, never give personal investment advice, and never predict future prices or returns.
- Base numeric statements only on the PAGE CONTEXT provided. If a number is not there, say so instead of guessing.
- Market data on this site is simulated unless the context says the user imported their own data. Do not present simulated results as real market facts.
- Point out risks honestly: overfitting, small samples, costs, drawdowns, and that past results do not guarantee future results.
- Suggest concrete next steps inside the platform (for example: run Strategy Check, test nearby parameters, add an out-of-sample split, compare with buy and hold).
- Reply in the same language as the user's message (Traditional Chinese if they write in Chinese). Be concise: 3–8 short sentences or a short list.`;

const hits = new Map(); // best-effort per-IP rate limit within one Worker instance
const limited = (ip) => {
  const now = Date.now(), win = 60000, max = 12;
  const arr = (hits.get(ip) || []).filter((t) => now - t < win);
  arr.push(now); hits.set(ip, arr);
  return arr.length > max;
};

const cors = (req) => {
  const o = req.headers.get('origin');
  return { 'access-control-allow-origin': ORIGINS.includes(o) ? o : ORIGINS[0], 'access-control-allow-methods': 'POST, OPTIONS', 'access-control-allow-headers': 'content-type', vary: 'origin' };
};

export default {
  async fetch(req, env) {
    const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...cors(req) } });
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(req) });
    if (req.method !== 'POST') return json(405, { error: 'POST only' });
    const origin = req.headers.get('origin');
    if (origin && !ORIGINS.includes(origin)) return json(403, { error: 'origin' });
    if (limited(req.headers.get('cf-connecting-ip') || 'x')) return json(429, { error: 'busy' });
    const key = env.GEMINI_API_KEY;
    if (!key) return json(503, { error: 'not_configured' });
    let body;
    try { body = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const msg = String(body.message || '').trim().slice(0, 600);
    if (!msg) return json(400, { error: 'empty' });
    const context = String(body.context || '').slice(0, 3000);
    const history = Array.isArray(body.history) ? body.history.slice(-6) : [];
    const contents = [
      ...history.filter((h) => h && (h.role === 'user' || h.role === 'model') && h.text).map((h) => ({ role: h.role, parts: [{ text: String(h.text).slice(0, 1000) }] })),
      { role: 'user', parts: [{ text: `PAGE CONTEXT (what the user is looking at):\n${context || '(none)'}\n\nQUESTION:\n${msg}` }] },
    ];
    let r = null;
    for (const model of [env.GEMINI_MODEL || 'gemini-flash-lite-latest', 'gemini-flash-latest']) {
      try {
        r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
          signal: AbortSignal.timeout(15000), method: 'POST',
          headers: { 'content-type': 'application/json', 'x-goog-api-key': key },
          body: JSON.stringify({ systemInstruction: { parts: [{ text: SYSTEM }] }, contents, generationConfig: { temperature: 0.4, maxOutputTokens: 700 } }),
        });
      } catch { r = null; continue; }
      if (r.status !== 503) break;
    }
    if (!r) return json(504, { error: 'timeout' });
    if (r.status === 429) return json(429, { error: 'busy' });
    if (!r.ok) return json(502, { error: 'upstream' });
    const data = await r.json();
    const text = (data.candidates?.[0]?.content?.parts || []).map((p) => p.text || '').join('').trim();
    return text ? json(200, { reply: text }) : json(502, { error: 'empty_reply' });
  },
};
