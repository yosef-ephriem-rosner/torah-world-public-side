# Phone line (shiurim, AI Q&A, read-aloud)

Code: `worker/phone.js` (TwiML webhooks at `/api/phone`). Menu: 1 = shiurim, 2 = ask a question (reads out the two nearest sources from the site's texts, no AI answer; tells the caller to ask a rav for halacha), 3 = read a text aloud.

## Your own number / "unlimited" plan?
- A normal SIM number or unlimited plan cannot run this: the line needs a phone provider whose servers call our webhook. Unlimited plans only cover *your own* calls.
- Options: (a) **new number from a provider** (Twilio, or Israeli providers such as Voicenter) pointed at `https://torah-world.yosefrosner39.workers.dev/api/phone`; (b) **keep your number** and forward it to the provider number (call-forwarding, you pay the forwarded leg), or port it to the provider (possible, needs paperwork); (c) an Israeli **1-800 / 1-700 toll-free** number so callers pay nothing (via a local provider; best for the target audience, also check kosher-phone compatibility).
- Callers pay their own plan (or nothing for toll-free); the line costs us per inbound minute (roughly cents) + number rental. Budget a few dollars a month for a small pilot.
- Israel numbers on Twilio need a regulatory address/documents; ask the provider.

## Setup
1. Create the provider account and number; set the voice webhook (HTTP POST) to `/api/phone` URL above.
2. `npx wrangler secret put TWILIO_AUTH_TOKEN` (requests are signature-checked; without it the line stays off).
3. Call it. Only shiurim with a rights attestation and an https audio link (mp3/wav) are played.
Limits: speech recognition in Hebrew is approximate, so the nearest sources may miss the question.
