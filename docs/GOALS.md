# Torah World: what we want to achieve

For every new session: read this first, then docs/HANDOFF.md (the state of the work today). This page holds the owner's goals. Change it when the owner adds or changes a goal, and write the date.
"Decided" = the owner's own word. "Idea" = he wants it, nothing is built yet.

## The aim
**A free library of Torah for everybody: all seforim and shiurim that may legally be given, easy to find and good to learn from, online and without internet.** No ads, no payment, a spread of Torah and not a business.

## Order of importance (decided 25 December 2026)
1. More seforim and shiurim, above all base seforim with their mefarshim: Tanakh, Mishnah, Gemara, Yerushalmi, Tosefta, Midrashim, Rif, Rambam, Tur, Shulchan Aruch.
2. More mussar, also of the mashgichim of this generation.
3. Searchers and importers are much more important than reading photos (OCR).
4. Better search.

## Goals
| Goal | Decided or idea | State on 25 December 2026 |
|---|---|---|
| Every important sefer complete, with its mefarshim on the page | decided | 2,521 seforim live. Several live seforim still lack parts: scripts/gaps/coverage.py, docs/gaps/coverage/ |
| At least two searchers that always look for new legal material, one that remembers and one that starts fresh | decided | running, Sunday to Thursday. 28 December 2026: "keep the reaserchers and importers and more round the clock" |
| Permission from living mechabrim, families, machonim and shiurim sites, each with a letter made for them | decided | first letters written; contacts and status only in the owner's private sheet |
| Shiurim on all of Torah, beside the daf, perek or siman | decided | Gemara: one English series on 35 masechtos |
| Many shiurim in one download: from daf X to Y, all shiurim on Nach, all of one speaker on Shmuel | decided | page `#/shiurim-download`, works for the Gemara series; every new series must be added there |
| Self-hosting: our own copies of the recordings, not only links | decided, later | links for now; tell the owner the monthly cost first |
| Voice to text for shiurim, so that they can be searched | decided, later | not started; needs a license or permission that allows transcripts |
| A version without internet that is copied from a memory card and passed on from person to person; also for rabbanim who do not want the internet | decided | built in two sizes on branch claude/offline-version, being tested; docs/offline/. 28 December 2026: he wants a new full top quality version, ready and on GitHub |
| Search that finds a sefer, a place or a sentence as people really type it | decided | docs/SEARCH_DESIGN.md; keep testing with real questions |
| Search by author, and the other ways that large seforim and shiurim companies offer: author, century, land, subject, sefer it explains, place (daf, siman, pasuk), kind (peshat, halacha, mussar), language, printed or computer-read text; for shiurim: speaker, sefer, daf or perek, subject, language, length; lists by author and by subject; filters beside the results; exact phrase, words near each other, without a word | decided 25 December 2026 | seforim: page `#/find` with author, subject, sefer it explains, years, kind of text, has shiurim; pages for every author; author box in the ordinary search (public/finder.js; after new books run scripts/authors/build_authors.py and build_finder.py). Still to do: the same for shiurim when there are more speakers, language filter, more place and century data |
| Gilyonos (weekly leaflets) with the original pages as the first view and the text behind them for search | decided | first: Azamra LeShimcha of Rav Amram Fried, by written permission (scripts/gilyonos/) |
| The page looks like the printed page (Vilna style), with a simple layout for phones | decided | live |
| Photos of the original print beside the text | decided | live, behind a warning |
| Typed text from printed seforim that exist nowhere as text (OCR) | decided, only with usage that is left over | one thread; look for typed text first |
| Our own free OCR model, also for handwritten chiddushei Torah | idea | no training on Claude's readings without Anthropic's written permission (docs/OCR_TRAINING.md) |
| Chavrusa: find a partner now or by appointment and learn on the same page | decided | live |
| AI chavrusa inside the site: explains hard places, knows the library, keeps to learning | idea | not started |
| Finding on which shelf a sefer stands, by camera, for a beis midrash | idea | not started |
| A small page about the Hizma idea, as a hope, linked from the footer and small places | decided 27 December 2026 | live: `#/hizma` (public/hizma.js); says plainly: only an idea, land not ours, nothing approved, no money collected |
| Versions for different publics (General, Haredi, Haredi strict, Lean, without Steinsaltz) | decided | live; a rav should still check docs/VERSIONS.md |

## Rules that stand above every goal
1. **Legal only.** Read the license on the source's own page, save the words and the link in the ledger (docs/LICENSE_GUIDE.md, docs/ledger). Unclear = ask or hold. On a "no", the text comes down.
2. **Holy names:** the exact way is in the next section. It stands above speed, neatness and every other rule here.
3. **Automatic work runs every day, Shabbat and Yom Tov included** (the owner, 29 December 2026; Shabbat first allowed 26 December after asking a rav). It must be started or scheduled before and need nobody. On Shabbat and Yom Tov, and close to them: no mail, no letters, no messages and no contact with any living person, above all no Jew.
4. **The owner's standing word:** publish all good seforim without asking. Good = clear license, no holy names left, no duplicate, nothing missing, samples read. Computer-read text gets a warning line.
5. Leave out Mendelssohn, Frankel, (I.H.) Weiss and missionary material.
6. If the site ever takes money or shows ads, all texts with a non-commercial license must come off first.
7. **This repository is public:** no contacts, phone numbers, private mail or secrets in it.
8. Spend no money without the owner's yes, and warn before very heavy use of the AI allowance.
9. Tell the truth in letters, on the site and to the owner: what is not ready is "in preparation"; what was not tested is "not tested".
10. **Letters say it openly** (the owner, 28 December 2026): at the bottom of every mail stands that an AI assistant writes and sends the mail and that important things are passed to the owner.
11. **Sessions:** the leading session may add sessions and replace old ones as needed, without asking (the owner, 25 December 2026). Replace one when its memory is nearly full or its work is done; write the new one's number, task and limits in docs/STATE.md, and choose its work by the order of importance above.

## Holy names: exactly how (the owner's words of 22 December 2026)
What he asked for: do not copy a file and then edit the original; **move the original by changing only its file location, and make a corrected copy from it, so that a name of G-d is never actually deleted.** Cover all the names, not only the four-letter one. Never spell the names out, so that they are not erased from a screen or from memory when the page changes.

**1. Never erase.** A file that holds a full holy name is never edited in place, never overwritten and never deleted.
   * Move it, unchanged, to a place that nobody uses (`sections/_dont-use/`, `sections/_dont-use-stage1/`, `before-names/`), and check that the moved file is whole.
   * Only then write the corrected copy, as a new file. The tool that does this in the right order is `scripts/divine_name/convert_move.py`.
   * The same for downloads, releases and backups: take them out of public view, do not delete them. The moved originals stay for good: no clean-up.

**2. Every new text goes in with the changed form.** The importers do it by themselves (upload_r2.py, upload_pack.py). The accepted forms:

| Name | Written on the site | In English |
|---|---|---|
| The four-letter Name | ד' (with its trope sign) | Hashem, or L-rd |
| The family of "Elokim" | a kuf in place of the heh: אלקים, אלקינו, אלוק | Elokim, Elokeinu, G-d |
| The short name | a kuf in place of the alef: קל | Kel |
| The name with shin | a kuf in place of the dalet: שקי | Shakkai |
| Tzevakos | צבקות (decided 25 December 2026; still to be done in the texts) | Tzevakos |
| The two-letter name | קה (decided 25 December 2026; still to be done) | Kah |
| Adnus | the word אדנות, and ד' only for the four-letter Name (decided 25 December 2026; being done in the texts). Text without vowels: only where it is certain, right before the four-letter Name or after "the name"; the rest goes on the list for a person | Hashem |
| "Ekyeh" | proposed: אקיה (same source); not decided | |

**3. Never write a name out**: not in a file, a commit, a test, a log, a chat or a screen. In code the letters stand as code points (`scripts/divine_name/names.py`, `names_en.py`). Tools print counts, not the words.

**4. Do not change ordinary words** that look like a name ("asks", "throws", "to them"). A doubtful place stays as it is and goes on a list for a person.

**5. Look again after every import**, also for letters that are parted by bold signs, vowels or a line break, and in headings, cross references and titles.

**6. Photos of old prints** show the print unchanged, behind a warning, until the rav who was asked has answered.

**7. Text without vowels:** the short name and the name with shin look like ordinary words there. Since 25 December names.py changes the name with shin (and the short name before it) also without vowels when it stands right after the short name or after "the name", unless a place name follows. Other places without vowels stay and go on a list for a person; searcher A counted 6,360 of them in the books of rounds 3 and 4. So "0 names left" from the tool does not cover these.

## What good work looks like
* A sefer goes live complete: text, headings, author, license, search, mefarshim tied to the page.
* Before new work on a sefer: look whether it is live already under another name or in another edition.
* Never lose live text: keep section ids and notes, keep the old files, write how to undo.
* Test on the live site after every change, on a computer and at phone width.

## Download without internet (30 December 2026)
* The online sites have a button and a page (`#/download`) from which the offline version is downloaded.
* There is also a downloadable version of "Haredi · strict", in a repository of its own.

## The version without internet: notes and updates (30 December 2026)
* Notes in it: own notes; in the fuller version also shared notes; in the strict version only notes of certified people.
* Every new download is the newest. A later download should be a much smaller update only, in the way of a GitHub update.
* Who is certified is decided by the owner: people the owner knows, well-known rabbanim, yeshiva lists and the like. No lists of names in this repository.
