# Krikbuzz Live | Walkthrough practice

## 20 minutes

1. First 3 minutes. Show the live demo and one new signup. Open a second tab and compare delivery numbers. Explain the difference between a ball sequence and legal deliveries. A wide increases seq and score without adding a legal ball.
2. Minutes 3–7. Show engine.py delivery and server.py tick. Trace a boundary from random outcome through the SQLite transaction and socket queue to render in index.html. Run rate = 6 × runs / legal balls. 4.5 overs means 29 legal balls.
3. Minutes 7–10. Show the unique prediction key and over lock. Demonstrate a duplicate refusal. Exact bucket yields 10 points, adjacent 3 and opposite 0. Test a chat message in two tabs.
4. Minutes 10–14. Disconnect a tab for 10 seconds. Reconnect with the last seq. Explain replay cutoff, queueing, heartbeat and per-client isolation. Demonstrate the saved score after an offline reload if verified.
5. Minutes 14–18. Ask “Who is the leading batter?”, “Who has the most runs so far?” and “Who will win?” Explain stored counters, model intent, unsafe input checks, chat rate limits and fallback. State the deployed commentary mode honestly.
6. Final 2 minutes. Present actual test results, limitations and next steps. Mention the tools that helped and what you personally changed and verified.

## Practice in Telugu

**ఒకే ఓవర్‌కి రెండుసార్లు prediction వస్తే?** Server game, innings, over, user కలిపి unique key వాడుతుంది. రెండో entryని database ఆపుతుంది. అప్పటికే over మొదలైతే server దాన్ని తీసుకోదు.

**Internet పోతే?** చివరిగా అందిన seq 42 అయితే, reconnect సమయంలో 42 పంపుతాం. ఆ సమయానికి 46 వరకు ఉంటే 43 నుంచి 46 వరకు ముందు పంపుతాం. ఆ తర్వాత queueలో ఉన్న కొత్త balls వస్తాయి.

**AI తప్పు score చెబితే?** లెక్కలు Pythonలో stored balls నుంచి వస్తాయి. Model చెప్పిన సంఖ్యను నేరుగా చూపించం. మన దగ్గర లేని future result అడిగితే చెప్పలేమని చూపిస్తాం.

**లక్ష మంది fans వస్తే?** ఒకే serverకి network, memory, database reads భారమవుతాయి. పలుచోట్ల WebSocket gateways, shared database, ఒక్క simulator, Redis ద్వారా event పంపిణీ ప్రతిపాదిస్తాను. ఇవి ఇంకా అమలు చేయలేదు.

## Three-line draft for the form

Krikbuzz Live simulates T20 matches with live scores, over predictions, a leaderboard and moderated fan chat.
Python, aiohttp, SQLite and WebSockets support ordered replay. AI assists commentary and question matching while stored balls supply the stats.
Next I would scale delivery across multiple gateways and test larger crowds.

Update the draft to match the verified deployment before submission. Only certify your own understanding after reviewing the implementation.
