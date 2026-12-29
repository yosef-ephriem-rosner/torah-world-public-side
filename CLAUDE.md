# Torah World
Read before any work:
1. `docs/GOALS.md`: what the owner wants to achieve, the order of importance, the rules.
2. `docs/STATE.md`: the state today, what runs, what is open. Details and older decisions: `docs/HANDOFF.md`.
3. `RUNBOOK.md`: how to build and deploy. `docs/LICENSE_GUIDE.md` and `docs/SOURCE_ONBOARDING.md` before importing anything.

Keep them true: a new goal or decision of the owner goes into GOALS.md, a changed state into HANDOFF.md, a finished change into PROJECT_STATE.md.
This repository is public: no contacts, private mail or secrets. A push to `main` deploys the live site; `[skip ci]` avoids it.
Work without a chat: `scripts/wake/` (look every 3 hours, one slim session for one job; jobs stand in `docs/queue.json`, results on the branches `wake-state` and `claude/auto-*`).
