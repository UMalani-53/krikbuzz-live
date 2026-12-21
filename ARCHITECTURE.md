# Krikbuzz Live architecture

~~~mermaid
flowchart TD
  A[Fan browser] -->|REST and since cursor| B[aiohttp server]
  C[2.5 second simulator] --> D[Score and settle]
  D -->|transaction| E[(SQLite WAL)]
  B <--> E
  D -->|after commit| F[Per-socket queues]
  F -->|WebSocket| A
  D --> G[Async commentary]
  G <--> H[LLM]
  G --> F
  B <-->|Moderation and fact selection| H
~~~

## Data and invariants

- users holds unique email, salted scrypt hash, name and role. sessions holds a token digest, user ID and expiry. Roles are fetched on each protected request.
- balls stores a global increasing seq, game number and full JSON score snapshot. Match ID demo loops after two innings, never resetting seq. A process restart loads the most recent snapshot. Overs are one-based for predictions. Wides and no-balls add one extra without consuming a legal delivery. The simulator excludes byes, run-outs and free hits. A chase ends on reaching the target. Rate is runs × 6 / legal balls, displayed as zero before the first legal ball.
- picks has a unique key on game, innings, over and user. A wide also locks the over. Only the next unopened over can be picked. A final partial over is settled at innings end. Exact earns 10, adjacent 3 and otherwise 0. Leaderboard totals span demo loops. chat stores id, user ID and text. Rate limit counts attempted submissions, including blocked messages.
- REST uses /api/auth/signup, /api/auth/login, /api/health, /api/matches and /api/matches/demo with /balls?since=N, /predictions, /leaderboard, /chat, /ask and admin-only /simulate. Send JSON with Authorization: Bearer TOKEN on protected routes. WebSocket uses /ws?matchId=demo&since=N. Handle ball, chat and commentary events separately.

## Walkthrough practice

**Network పోతే missed balls ఎలా వస్తాయి?** Browser చివరిగా చూసిన seq పంపుతుంది. ఉదాహరణకు 42 తర్వాత connection పోయి 46 దగ్గర తిరిగి వస్తే 43–46 ముందుగా వస్తాయి.

After the upgrade, register the queue and capture the cutoff without yielding. Send rows in ascending order through that cutoff, then drain queued events. On overflow disconnect so the client can replay. The browser retains 60 recent deliveries, first loads a short snapshot and resumes from the last sequence. Refresh starts a new snapshot. Chat reloads the latest 50 messages separately.

**AI తప్పు సంఖ్య చెప్పకుండా ఎలా ఆపుతాం?** Runs, wickets అన్నీ stored balls నుంచి Python లెక్కిస్తుంది. Model ఇచ్చిన కొత్త సంఖ్యను నేరుగా చూపించదు.

A fixed server fact map supplies the answer. An allowed question or constrained model intent selects a key. Unknown requests get a refusal. Classification can still misunderstand wording. One startup request selects between two valid renderings for each outcome, with a template until the model responds. The score never awaits the model.

**ఒక లక్ష మంది fans వస్తే ఏ సమస్య వస్తుంది?** Single processలో socket memory, network bandwidth, replay reads, synchronous database work bottlenecks కావచ్చు.

For scale, split WebSocket gateways across hosts, keep a single elected simulator, migrate to shared durable storage, publish committed events through Redis, recover sequence gaps from storage and use distributed limits. Cache score snapshots, paginate large histories and monitor queue depth, event-loop lag, delivery latency and model costs. This design is a future plan.

## Deployment boundaries

A single Docker app container owns the SQLite volume and one simulator. The standalone profile terminates TLS with Caddy. Existing host-level proxies can instead use the loopback binding. Public API replies and the service worker exclude secrets. Local browser storage contains a public score snapshot. Auth is per tab and logout revokes the token server-side. REST replays stream committed rows in batches of 128 through a fixed cutoff. The optional per_ball provider mode chooses among three allowed lines for each delivery and falls back to startup styles when unavailable.
