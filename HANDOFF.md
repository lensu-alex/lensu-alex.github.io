# Handoff
Front page of https://lensu-alex.github.io/ : one band per study hub, links into each, and "Continue reading" from the hubs'
localStorage (same address, key prefixes pa / alg / calc / csa / ttcs). One file, index.html, no build.
New hub = one line in HUBS and one in the noscript list (`soon: true` shows it as "opening soon").
**Next:** add the Web Technologies hub (web-study-hub) once it is live.

**Owner's button (2026-12-25):** "Check for new lessons" shows only in browsers that opened `/update?setup` in the claude-remote app once (stored as `hubs.me`; the page keeps only a SHA-256 of the app's address). It opens the app's `/update`, which starts a Claude task on the laptop that is on (`remote on`), using the skill `update-study-hubs` in ~/.claude-sync/skills (sources and last seen state: `check-sources.py`, `sources.json`).
