# Torah World without internet

A folder that opens from `index.html` by double click (Chrome, Edge, Firefox), without a server, without installing, without any request to an outside address.

## Build it again
```
python3 scripts/offline/fetch.py  <cache> --size basic            # reads R2, read only; can be stopped and started again
python3 scripts/offline/build.py  <cache> <out>/TorahWorld --size basic --zip
python3 scripts/offline/fetch.py  <cache> --size full --english
python3 scripts/offline/build.py  <cache> <out>/TorahWorld-full --size full --english --zip
```
For fresh data use a new cache folder. The downloader keeps 200 of the 1,200 shared requests (5 minutes) free for other jobs. Never put the output in git.

| Option | Meaning |
|---|---|
| `--size` | `basic` = the list in `scripts/offline/books.py`; `full` = every sefer with text (photo-only seforim are left out) |
| `--version` | `general`, `haredi`, `strict`: the same rules as the site (`public/versions.js`), but what is left out is not in the folder at all. Default: basic = haredi, full = general |
| `--english` | also the English translations (folder `english/`; it may be deleted, the rest keeps working) |
| `--private <dir>` | folder with the texts of seforim that are allowed only in this version (`docs/offline_only.json`) |

## Tests
```
node    scripts/offline/test_reader.js  <library> <screenshots>             # Chromium, network off, computer and phone width
python3 scripts/offline/test_firefox.py <firefox> <library> <screenshots>   # real Firefox inside "unshare -n" (no network exists there)
python3 scripts/offline/compare_live.py <library> --seforim 10 --each 3     # word for word against the live site (about 40 requests)
```
`build.py` opens every finished file again and stops if a full holy Name is left in Hebrew (or in Latin letters in the translations).

## How it works
* `data/<shelf>/<sefer>.m.js` chapters, sources; `.t<n>.js` text; `.c<n>.js` mefarshim. Each is a script with packed text (deflate, base64), because a page opened from a file may load scripts but may not fetch files.
* The reader (`scripts/offline/reader/`) uses `public/companions.js` unchanged, so separate seforim such as the Mishnah Berurah stand beside their base text as on the site. Its `fetch` is answered from the folder.
* `docs/offline_only.json`: list of seforim whose mechaber allowed only this version. Empty now.
* `scripts/offline/shiurim_addon.py`: optional folder with the daf shiurim of Rav Dovid Grossman (Dafyomi.org, CC BY-NC-ND 3.0, 11.6 GB for all), copied over the library; not part of the zip.
