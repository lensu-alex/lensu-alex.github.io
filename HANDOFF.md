# Handoff

"Exam Prep", the front page of all study hubs (named by the owner, 2026-12-25): https://lensu-alex.github.io/ (this repo, `index.html`, no build step).

- **Page:** `HUBS` lists the subjects (plus the `<noscript>` list); `DRAW` has one small drawing per subject that follows the pointer.
  "Continue" comes from each hub's `<key>.last` in localStorage. Font: Schibsted Grotesk (OFL, `fonts/`).
- **Local version (`local/`):** `start.sh` starts `server.py` on http://localhost:8640: this page plus every `../<name>-study-hub`, with each hub's
  own `exams/server.py` doing the grading through Claude Code. Only this computer can reach it; requests from other websites are refused.
  `make-shortcut.sh` puts one "Exam Prep" shortcut on the Desktop (run once per laptop; done on the Mac, **still to do on the Linux laptop**).
  The old per-hub ports 8642-8647 redirect here, and their saved progress is copied on the first visit. Log: `~/.cache/study-hubs/server.log`.
- **Owner's button "Check for new lessons":** opens `/update` in the claude-remote app, which starts a task on the laptop that is on (`remote on`) with the skill
  `update-study-hubs` (in ~/.claude-sync/skills; sources and last seen state there). On the public page it shows only in browsers that opened
  `/update?setup` in that app once (the page keeps just a SHA-256 of the app's address); locally the address comes from `~/.config/study-hubs.json`.

**Linux laptop:** the hubs must sit next to this repo and be named `<name>-study-hub`; an older TTCS clone there is called `TTCS-Course` (rename it, or add the path to `~/.claude-sync/paths.local`).

**Next:** nothing required.
