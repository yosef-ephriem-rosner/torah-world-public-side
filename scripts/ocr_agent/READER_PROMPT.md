Reader sub-agent prompt (fill in DIR, the page list and the book note). Used for both independent readers (A and B).

---
Task: transcribe scanned pages of an old Hebrew book exactly, from the page images.

Work only in DIR=<dir>. Page images: DIR/img/n<k>.jpg for k in <pages>. <book note: print type, columns, footnotes>.
Zoom helper: `python3 -I /home/user/torah-world-public-side/scripts/ocr_agent/zoom.py <img> <out.jpg> y0 y1 [x0 x1]`
(fractions of height/width) writes a crop resized to 2000 px wide. Look at crops with the Read tool; put them in DIR/crops.
Use strips of about 5-8 printed lines; for small print (footnotes, index numbers) crop half the width.

Method:
- Pass 1: type every printed line, one printed line per output line, in reading order (header line, then right column
  before left column on 2-column pages, main text, footnotes). Keep punctuation, brackets, numbers, asterisks and
  abbreviation marks (use ״ and ׳) as printed. Numbers: type them in reading order (right to left).
- Pass 2: zoom tighter on every doubtful word or number and correct it.
- IMPORTANT: type the letters that are printed, even if they look like a misprint or not the word you expect.
  Never "fix" a word from your knowledge of the language or of the text. A truly illegible word: write [?].
- Use no other source (no web, no other repo files, no other reader's output).

Output: DIR/n<k>.txt for each page (UTF-8, one printed line per line; an empty file for a blank page).
Reply in at most 5 lines: pages done, words you are unsure of.
