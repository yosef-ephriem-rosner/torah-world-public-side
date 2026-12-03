#!/usr/bin/env bash
# Full AI-links run: corpus (public API) -> candidates -> dedupe -> approve (measured thresholds) -> publish. Env: CLOUDFLARE_API_TOKEN.
# Usage: scripts/ai/run_all.sh [work dir]   (set DRY=1 for a dry run of the publish step)
set -euo pipefail
D=${1:-ai-work}; A=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D"; cd "$D"
curl -s -A "Mozilla/5.0 tw-ai" https://torah-world.yosefrosner39.workers.dev/api/catalog > catalog.json
python3 "$A/fetch_corpus.py" >/dev/null           # Tanakh, Mishnah, Bavli, Mishneh Torah, Shulchan Arukh, Tur
python3 "$A/fetch_corpus.py" Tosefta >/dev/null
py="python3 -I"
$py $A/pasuk.py corpus pasuk_all.jsonl --src-prefix bavli-,mishnah-,halakhah- --only tanakh-,bavli-,mishnah-,halakhah-
$py $A/halakha.py corpus halakha_all.jsonl --src bavli- --tgt halakhah-mishneh-torah,halakhah-shulchan-arukh,halakhah-tur --only bavli-,halakhah-
$py $A/halakha.py corpus mish_hal_all.jsonl --src mishnah- --tgt halakhah-mishneh-torah,halakhah-shulchan-arukh --only mishnah-,halakhah-
$py $A/halakha.py corpus tos_mish_all.jsonl --src tosefta- --tgt mishnah- --only tosefta-,mishnah-
$py $A/halakha.py corpus gem_mish_all.jsonl --src bavli- --tgt mishnah- --only bavli-,mishnah-
for n in pasuk halakha mish_hal tos_mish gem_mish; do $py $A/dedupe.py ${n}_all.jsonl ${n}_new.jsonl; done
$py $A/approve.py pasuk pasuk_new.jsonl pasuk_ok.jsonl; $py $A/approve.py halakha halakha_new.jsonl halakha_ok.jsonl
$py $A/approve.py halakha_mishnah mish_hal_new.jsonl mish_hal_ok.jsonl; $py $A/approve.py parallel tos_mish_new.jsonl tos_mish_ok.jsonl; $py $A/approve.py parallel gem_mish_new.jsonl gem_mish_ok.jsonl
$py - <<'PY'
import json
out = open('all_ok.jsonl', 'w')
for f, k in (('pasuk_ok', 'pasuk'), ('halakha_ok', 'halakha-gemara'), ('mish_hal_ok', 'halakha-mishnah'), ('tos_mish_ok', 'parallel-tosefta'), ('gem_mish_ok', 'parallel-gemara-mishnah')):
    for l in open(f + '.jsonl'):
        r = json.loads(l); r['kind'] = k; out.write(json.dumps(r, ensure_ascii=False) + '\n')
PY
$py $A/publish.py all_ok.jsonl ${DRY:+--dry-run}
