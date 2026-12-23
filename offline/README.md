# Offline edition (USB drive / PC without internet)

The offline edition **is the live site**: the same page (`public/`), the same server code (`worker/`), the same data (R2), in one folder that opens from `file://`.

| Step | File |
|---|---|
| Copy the data in use from R2 (read only, resumable) | `fetch_r2.py`, `legacy.py` (cross references kept in D1, read from the public site) |
| Pack it into 2 MB script files `data/<book>/<n>.js` + `data/dir.js`; apply the holy-name spelling once more | `pack.py` |
| Bundle `worker/index.js` + SQLite (sql.js) into `app/engine.js`; adapt `public/` | `build_app.py`, `bundle.mjs`, `src/engine.js`, `src/store.js`, `src/db.js` |
| A4/A3 Vilna-style printing | `src/print.js` |
| Daf yomi, help, backup, "ברכות ב ע״א" lookup, hiding online-only links | `src/addon.js` |
| Ready-made A4 PDFs of the Shas | `make_pdfs.js` |
| Check a finished folder with the network blocked | `test.js` |

- All steps: `offline/make_all.sh WORKDIR`. Publish: run the workflow "Offline edition (build + release)".
- `window.fetch` for `/api/...` is answered by the Worker code in the page. R2 = the packed files, D1 = a local SQLite file in IndexedDB with one always-signed-in user. No online users, notes or other personal data are included.
- Data files hold gzip bytes as text and are loaded with `charset="windows-1252"` (1 byte = 1 character), because browsers block `fetch` on `file://`.
- Needs the internet, so not offline: chavrusa, handwriting transcription, sefer requests, feedback, AI query help.
- Free distribution only (CC BY-NC / CC BY-SA texts).
