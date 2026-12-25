# Krikbuzz Live

A mobile-first simulated T20 match centre. Python 3.12, aiohttp, SQLite and native browser JavaScript. One process serves the UI, REST API and WebSocket stream. No Node build step.

## Windows quick start

Extract the ZIP. Open the krikbuzz folder in VS Code and choose Terminal → New Terminal. With Python 3.12 installed, run these from the folder containing server.py.

~~~powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe checks.py
.\.venv\Scripts\python.exe server.py
~~~

Visit http://127.0.0.1:8080 in two tabs. Leave the terminal running. Stop with Ctrl+C. On macOS/Linux use python3 -m venv .venv and .venv/bin/python for subsequent commands.

## Test logins and configuration

- Public feed needs no account. Choose Sign in → Create account. For a disposable local fan try fan@example.test with a new password of at least eight characters. No account is preloaded. Sign in separately in both tabs to compare chat. Session tokens expire after 24 hours. Sign out clears this tab's token.
- Copy .env.example to .env for local configuration. Use an unused ADMIN_EMAIL and a long random ADMIN_PASSWORD before first launch to seed an admin. Public signup always creates fans. Never share admin credentials in the public repository. Removing the variables does not remove an existing database account.
- For live AI, configure LLM_KEY, LLM_URL and LLM_MODEL on the server. Use an available OpenAI-compatible chat completions endpoint and supported model. The example settings are unverified. Restart after changing configuration. Never commit .env, keys, database files or private logins.
- No key means local templates, limited question matching and keyword filtering only. With a key, fan text and questions go to the provider. Inform testers and avoid personal data. At startup the model selects a style per outcome. Each delivery is rendered locally using that style and actual ball facts. Check for commentary frames in browser Network → WS. Invalid responses retain the template. Model errors on chat return 503. Q&A uses current-game data only. Try “Who is the top scorer?”, “How many sixes?” and “Who will win?” (refusal).
- A single startup call selects commentary styles. Chat and questions use separate calls. Local limits of 9 requests per minute and 95 per rolling day reset on restart. Provider limits apply independently. Test moderation and model availability on the deployed app.

## Status and tests

Local backend tests cover M1–M5 basic contracts including 50 connections, replay, scoring, admin access, keyword rejection and throttling. M6 provider logic tested with a mocked model only. M7 UI implemented, pending visual and accessibility testing. Voice input appears on supported browsers and requires microphone permission. Offline scorecard implemented, pending real browser verification. No Redis, innings summary or push. Hosted URL pending.

Run checks.py without Python optimization. It uses an in-memory database and no external AI. For manual testing, disconnect one tab for 10 seconds, reconnect and compare the last deliveries. Check that a pick submitted twice is rejected, the leaderboard updates when the over ends, and a chat message appears in another tab. Test on mobile and desktop. Verify the live URL in an incognito window.

## Deployment checklist

Use an always-running Python service with WebSocket upgrades, HTTPS and a persistent writable disk. Install with pip install -r requirements.txt and start with python server.py. Set DB_PATH to an absolute file on the mounted disk, e.g. /data/match.db. PORT defaults to 8080. Run exactly one instance and one process. Disable sleeping, configure proxy timeouts above 60 seconds and check uptime through Jan 31. Monitor disk growth. Back up the database. Use provider secrets. Configure request limits at the edge, especially for signups, long replays and AI usage. Verify GET /api/health and run python live_check.py https://YOUR-OWN-HOST with synchronized clocks from another network. This checks 50 clients and replay.

Deployment instructions are in HOSTING.md.

## AI usage log

ChatGPT/Codex drafted the simulator, backend, frontend, tests and documentation from the supplied Round 2 brief. Local backend checks and JavaScript syntax checks ran during drafting. Local Windows browser checks showed live scoring, login, chat, prediction and Q&A. The first live provider attempt returned ClientResponseError. Codex revised model configuration, error logging and commentary caching. The Windows console later showed AI READY for Groq style selection. Day 2 changes prepared with Codex include leading-batter matching, logout, streamed history, local offline score snapshots and VPS configuration. Provider calls in automated tests are simulated. This build still needs live provider and hosted tests.


## AI budget and offline mode

Default COMMENTARY_MODE=per_ball attempts one factual AI selection per delivery within the configured budget. COMMENTARY_MODE=cached uses startup style choices. Cached fallback is explicitly marked as non-per-ball AI. At 2.5 seconds between deliveries this requires about 34,560 calls per day plus interactive calls. Set AI_RPM and AI_RPD only within your approved budget. When the cap is reached, cached commentary continues and provider-dependent chat fails closed with 503. Exact question aliases use the scorebook directly. Other allowed paraphrases can use model classification. No model can write numeric statistics to the response.

After one online visit on HTTPS or localhost, the worker caches public UI assets. The browser saves the last 12 public deliveries and batting totals for offline display. Disconnect, reload and check the timestamp. Reconnect and verify updated scores. Voice input uses browser speech recognition where available. Chat and private responses are not cached by the worker.
