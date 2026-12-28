# Handoff, full: importer5. 28 December 2026
Read HANDOFF-short.md first. Session: session_01HZLToi66Z8Jni6ejC1EwyX

## How it was built
* Items: archive.org search, creator exactly "Yitzhak" (1,062). Each record read once, one request a second.
* Proof of the account: all 267 items that his two feeds link to were uploaded by one account. Only that account is kept. The mail address is never written; a hash of it is compared.
* One item often holds 2 or 3 deliveries of one subject: each sound file is a recording; same md5, size and length, or same length within a second, is taken once.
* Place: only from the item's own title (parashah, Yehoshua perek, daf or masechta, Haburah with HM siman). No clear place: Shiurim page only.
* Parashah stands on its perek range in the Chumash.
* scripts/ledger covers seforim only, so licenses are listed in docs/shiurim/yitzhak_grossman.json and docs/shiurim/SOURCES.md.

## Tested
10 places at 390 and 1200 px in Hebrew and English (branch files over the live site's data): no page errors, no horizontal scroll. 30 of 30 sound files answered a HEAD request. No audio listened to; full download (70.4 GB) not run.

## The owner's way of working, as learned here
Result first, short, literal words; tables for data; do the steps, do not list them as to-do; say the truth plainly.

## Not saved, on purpose
The cache of item records and the test screenshots (scratch folder of the container): the records can be read again in about 45 minutes, and a public repository is no place for raw account records.
