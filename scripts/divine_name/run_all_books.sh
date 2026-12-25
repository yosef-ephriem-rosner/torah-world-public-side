# all remaining books, base sefarim first; stops starting new work at 16:15
cd /home/user/torah-world-public-side; S=/tmp/claude-0/s/578445011238/scratchpad; export CLOUDFLARE_API_TOKEN=x
while pgrep -f "convert_move.py packs --stage stage2" >/dev/null; do sleep 3; done
python3 - > $S/order.txt <<'P'
import json
b=json.load(open('/tmp/claude-0/s/578445011238/scratchpad/c4.json'))['books']; o=['Tanakh','Midrash','Musar','Halakhah','Chasidut','Kabbalah','Jewish Thought','Responsa']
for x in sorted((x for x in b if x['cat']!='Liturgy' and not x.get('photo')),key=lambda x:(o.index(x['cat']) if x['cat'] in o else 99, x['id'])): print(x['id'])
P
split -l 25 -d -a 3 $S/order.txt $S/ob_
for f in $S/ob_*; do [ $(date +%s) -ge $(date -d '2026-12-25T14:14:00Z' +%s) ] && { echo "TIME, next: $f"; break; }; timeout 600 python3 scripts/divine_name/convert_move.py packs --stage stage2-20261225 --state $S/st2.txt --only $(paste -sd, $f) || { echo "ERR $f"; break; }; done
