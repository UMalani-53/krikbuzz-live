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
- No key means local templates, limited question matching and keyword filtering only. With a key, fan text and questions go to the provider. Inform testers and avoid personal data. Model commentary selects a factual line per ball asynchronously. Check for commentary frames in browser Network → WS. Invalid responses retain the template. Model errors on chat return 503. Q&A uses current-game data only. Try “Who is the top scorer?”, “How many sixes?” and “Who will win?” (refusal).
- Each 2.5 s tick requests one AI selection when enabled. Continuous operation can reach 34,560 requests per day plus chat and questions. Check billing and quotas before enabling. Test moderation and model availability on the deployed app.

## Status and tests

Local backend tests cover M1–M5 basic contracts including 50 connections, replay, scoring, admin access, keyword rejection and throttling. M6 provider logic tested with a mocked model only. M7 UI implemented, pending visual and accessibility testing. Voice input appears on supported browsers and requires microphone permission. No Redis cluster, innings summary, push or offline PWA. No live URL or public repo created by this package.

Run checks.py without Python optimization. It uses an in-memory database and no external AI. For manual testing, disconnect one tab for 10 seconds, reconnect and compare the last deliveries. Check that a pick submitted twice is rejected, the leaderboard updates when the over ends, and a chat message appears in another tab. Test on mobile and desktop. Verify the live URL in an incognito window.

## Deployment checklist

Use an always-running Python service with WebSocket upgrades, HTTPS and a persistent writable disk. Install with pip install -r requirements.txt and start with python server.py. Set DB_PATH to an absolute file on the mounted disk, e.g. /data/match.db. PORT defaults to 8080. Run exactly one instance and one process. Disable sleeping, configure proxy timeouts above 60 seconds and check uptime through Jan 31. Monitor disk growth. Back up the database. Use provider secrets. Configure request limits at the edge, especially for signups, long replays and AI usage. Verify GET /api/health and run python live_check.py https://YOUR-OWN-HOST with synchronized clocks from another network. This checks 50 clients and replay.

Create a new public GitHub repository during the event. Review files before committing. Make real incremental changes over five days and record what you tested. Keep the public README accurate. Complete the AI walkthrough after submitting. Never claim untested results or certify understanding until you can explain the code.

## AI usage log

ChatGPT/Codex drafted the simulator, backend, frontend, tests and documentation from the supplied Round 2 brief. Local backend checks and JavaScript syntax checks ran during drafting. Browser testing and real provider calls were unavailable. Record your own changes, tools, verification dates, test results and deployment details here before submission.
