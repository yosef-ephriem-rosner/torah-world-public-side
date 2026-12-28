# Checks of the visuals (step 3 of docs/VISUALS.md)
The checking pass is made after the drawing, with every source opened again on the live site. Two parts:
1. **Machine:** `python3 scripts/visuals/check.py <work>` loads each source fresh and compares every quotation word by word (vowels and trope left out).
2. **Reading:** `check.py <work> <id> --read` prints the visual beside its sources in full; every cell, number and name is compared with them.

Who checked: the builder session in a separate pass, not a second person. A rav or talmid chacham has not looked at them yet.

## Shemos, Vaera and Bo
| Visual | Sources opened | Result |
|---|---|---|
| ex-makkos (7:14) | Shemos 7:15-10:23, 11:4-8, 12:13, 12:29; Rashi 7:19, 8:12; Ibn Ezra 8:12 | Corrected: pestilence, 9:6 "all the livestock" added. Now agrees. Shown |
