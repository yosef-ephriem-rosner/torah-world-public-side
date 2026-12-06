# Handwriting agent (scheduled Claude Code task)

The site queues uploads in D1 (`hw_jobs`) + R2 (`hw/<id>/<n>.<ext>`). This agent does the typing.

## Setup (once)
1. Make a long random token. Add it as Worker secret `HW_AGENT_TOKEN` (`npx wrangler secret put HW_AGENT_TOKEN`) and as env var in the agent's environment.
2. Create a scheduled task (e.g. every 15 min) on a session with model **Opus, effort high**, with this prompt:

> Run `python3 scripts/hw/agent.py pending`. For each job: `agent.py fetch <id> /tmp/hw<id>`, then Read every page image and transcribe it faithfully (keep line breaks, mark page breaks as `--- עמוד N ---`; use the job's language and hint; do not correct the author, expand abbreviations only in brackets). Then a SECOND PASS on every doubtful word: re-read the image closely (crop/zoom with PIL if needed), use context/the hint/Torah sources to decide. Repeat up to 3 passes. Words still unreadable stay as `[?]` and go in `unclear` (page, line, best guess, why). If `prior_text`/`prior_unclear` exist (user asked for another round), start from them and apply the user's hint. Submit with `agent.py submit <id> result.json`. If a photo is unreadable, submit status `failed` with a helpful note (e.g. retake in daylight).

## Result format
`{"text": "...", "unclear": [{"page":1,"line":"3","text":"ברכ[?]","note":"smudged"}], "note": "optional message to the user", "status": "ok"}`
Status becomes `done` (no unclear), `review` (unclear remain; user can send hints and requeue), or `failed`.

## Privacy
Images are only readable by the owner and the agent token; user can delete anytime (`/api/hw/:id/delete`). Do not copy images or text elsewhere.

## Long shiurim (audio > 24 MB)
In-site AI transcription (Whisper, with timestamps + auto topic tags) handles files up to ~24 MB. For longer audio the agent downloads the audio, splits it with ffmpeg into ~10-minute chunks, transcribes (Whisper/faster-whisper or Claude), and posts `POST /api/shiurim/<id>/segments` with `Authorization: Bearer $HW_AGENT_TOKEN` and `{"segs":[[seconds,"text"],...],"tags":"a,b","by":"AI (...)"}`. The shiur page then shows clickable timestamps and a "find where in the shiur" search.
