# all books in packs, 25 at a time, with the names tool. Resumes by itself. Usage: run_all_books.sh ORDER_FILE STATE_FILE STAGE END_TIME_UTC
# New STAGE name + new STATE file for every new rule, so that no moved original is ever overwritten.
cd "$(dirname "$0")/../.."; export CLOUDFLARE_API_TOKEN=${CLOUDFLARE_API_TOKEN:-x}; O=$1; ST=$2; STAGE=$3; END=$(date -d "$4" +%s); touch $ST; D=$(mktemp -d); split -l 25 -d -a 3 $O $D/b_
for f in $D/b_*; do fails=0
 grep -vxFf $ST $f > $f.todo || continue
 while :; do left=$((END-$(date +%s))); [ $left -le 30 ] && { echo "TIME, next: $(head -1 $f)"; exit; }
  before=$(wc -l < $ST); timeout $((left+90)) python3 scripts/divine_name/convert_move.py packs --stage $STAGE --state $ST --only $(paste -sd, $f) && break
  [ $(wc -l < $ST) = $before ] && fails=$((fails+1)); echo "ERR $(head -1 $f)"; [ $fails -ge 3 ] && break; sleep 20
 done; done; echo FINISHED
