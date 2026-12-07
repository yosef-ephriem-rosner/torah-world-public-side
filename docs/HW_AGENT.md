# Handwriting agent (scheduled Claude Code task)

The site queues uploads in D1 (`hw_jobs`) + R2 (`hw/<id>/<n>.<ext>`). This agent does the typing.

## Setup (once)
1. Make a long random token. Add it as Worker secret `HW_AGENT_TOKEN` (`npx wrangler secret put HW_AGENT_TOKEN`) and as env var in the agent's environment.
2. Create a scheduled task (e.g. every 15 min) on a session with model **Opus, effort high**, with this prompt:

> DEFAULT PIPELINE (same as the book-OCR pipeline, docs/OCR_AGENT.md; Opus, effort high). Run `python3 scripts/hw/agent.py pending`. For each job: `agent.py fetch <id> /tmp/hw<id>`, read every page image and transcribe faithfully (keep line breaks, mark page breaks `--- עמוד N ---`; use the job's language and hint; do not correct the author; expand abbreviations only in brackets).
> Pass 1: transcribe. Pass 2: re-check every doubtful word against the image (crop/zoom with PIL if needed; use context, the hint and Torah sources). Pass 3: only on the sections/lines you still judge unsure - look again at higher zoom. Words still unreadable stay `[?]` and go in `unclear` (page, line, best guess, why). If `prior_text`/`prior_unclear` exist (user asked for another round), start from them and apply the user's hint. Submit with `agent.py submit <id> result.json`. If a photo is unreadable, submit status `failed` with a helpful note (e.g. retake in daylight).
> ONLY if the job has `train_ok: 1` (the user opted in): also append one line per page to `data/ocr_train/handwriting.jsonl` (`{"source":"hw","job":<id>,"page":N,"text":...,"quality":...,"print":"handwriting"}`) and keep the image for training by copying it to R2 key `ocrtrain/hw/<id>/<n>` (never for jobs without the opt-in; never commit the images to git).

**Engine switch:** this agent is the default. When our own OCR model (docs/OCR_TRAINING.md) is good enough, use it for pass 1 and keep Claude for passes 2-3 and for sections the model is unsure about.

## Result format
`{"text": "...", "unclear": [{"page":1,"line":"3","text":"ברכ[?]","note":"smudged"}], "note": "optional message to the user", "status": "ok"}`
Status becomes `done` (no unclear), `review` (unclear remain; user can send hints and requeue), or `failed`.

## Privacy
Images are only readable by the owner and the agent token; user can delete anytime (`/api/hw/:id/delete`). Do not copy images or text elsewhere.

## Long shiurim (audio > 24 MB)
In-site AI transcription (Whisper, with timestamps + auto topic tags) handles files up to ~24 MB. For longer audio the agent downloads the audio, splits it with ffmpeg into ~10-minute chunks, transcribes (Whisper/faster-whisper or Claude), and posts `POST /api/shiurim/<id>/segments` with `Authorization: Bearer $HW_AGENT_TOKEN` and `{"segs":[[seconds,"text"],...],"tags":"a,b","by":"AI (...)"}`. The shiur page then shows clickable timestamps and a "find where in the shiur" search.
