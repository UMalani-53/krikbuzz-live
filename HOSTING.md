# VPS deployment

For a Linux VPS with Docker Engine and Docker Compose v2. Use one deployment. Do not reinstall a server or remove existing proxy services. Shared web hosting requires separate verification of backend and WebSocket support.

1. Verify the public GitHub branch has Dockerfile, compose.yaml, sw.js, cricket.svg, manifest.webmanifest and the updated Python files. Use a fresh checkout on the VPS.

~~~sh
git clone https://github.com/UMalani-53/krikbuzz-live.git
cd krikbuzz-live
docker compose version
ss -ltn
umask 077
nano .env
~~~

2. In the private editor put DOMAIN=your.actual.hostname and LLM_KEY=your_private_key on separate lines. Replace the examples locally. Add ADMIN_EMAIL and ADMIN_PASSWORD with a unique strong password for an optional test admin. Never publish this file. Save with Ctrl+O, Enter and Ctrl+X. Use a hostname whose DNS points to this VPS. Confirm A and any AAAA records before issuing HTTPS certificates. Use docker compose config --quiet for validation without printing secrets.

3. If ports 80, 443 and loopback 18080 are free and the domain points to this VPS, start the standalone TLS proxy and app.

~~~sh
docker compose --profile standalone up -d --build
docker compose ps
curl -fsS http://127.0.0.1:18080/api/health
~~~

If another web server already owns 80/443, start only the app with docker compose up -d --build app. Set the existing host reverse proxy to forward the whole domain including /ws to http://127.0.0.1:18080 with WebSocket upgrade, HTTPS and an idle timeout over 60 seconds. A proxy running inside another container needs a shared Docker network and app:8080, not that container's loopback.

4. Check https://YOUR-HOST/api/health from another network. Open the root in an incognito window, sign up a fan and try a pick and chat. Run python live_check.py https://YOUR-HOST from a separate machine with aiohttp installed and synchronized clocks. Use only your own instance. Check startup logs for the model status. Monitor availability, disk space, backups and provider limits through Jan 31. Preserve the matchdata volume on every update. Never use down -v on a live deployment.
