# AI analyst worker

Cloudflare Worker that forwards questions from the site's AI analyst to Google Gemini.
The Gemini API key is stored as a Worker secret and never reaches the browser.

Deploy:

```
cd worker
npx wrangler secret put GEMINI_API_KEY
npx wrangler deploy
```

Then set `AI_ENDPOINT` in `index.html` to the deployed URL (https://tsl-ai.<account>.workers.dev/).
