#!/usr/bin/env bash
# save.sh FOLDER: the patch of a session becomes a checked branch claude/auto-*; the result goes to the branch wake-state. No AI. Never touches main.
set -euo pipefail
w=$1; top=$(git rev-parse --show-toplevel); base=$(git rev-parse HEAD); branch=''
git config user.name Claude; git config user.email noreply@anthropic.com
[ -s "$w/result.json" ] || echo '{"state":"failed","report":"The session left no result.","not_checked":"everything"}' > "$w/result.json"
if [ -s "$w/job.patch" ]; then
  name=$(python3 -c "import json,re,sys;print(re.sub(r'[^a-z0-9]+','-',json.load(open(sys.argv[1]))['id'].lower())[:40].strip('-'))" "$w/job.json"); try="claude/auto-$(date -u +%Y%m%d-%H%M)-$name"
  git checkout -q -b "$try"
  if ! git apply --index --binary "$w/job.patch"; then python3 -c "import json,sys;p=sys.argv[1];r=json.load(open(p));r.update(state='failed',report='The patch could not be applied. '+r['report']);json.dump(r,open(p,'w'))" "$w/result.json"; git reset -q --hard; python3 scripts/wake/guard.py "$w/result.json"
  else git commit -q -m "Auto: $name [skip ci]"; if python3 scripts/wake/guard.py "$w/result.json" "$base"; then git push -q origin "$try"; branch=$try; fi; fi
  git checkout -q --detach "$base"
else python3 scripts/wake/guard.py "$w/result.json"; fi
python3 scripts/wake/wake.py finish --job "$w/job.json" --result "$w/result.json" --state "$w/state.json" --branch "$branch"
s=$(mktemp -d)/state
if git fetch -q origin wake-state 2>/dev/null; then git worktree add -q --detach "$s" FETCH_HEAD; else git worktree add -q --detach "$s"; (cd "$s" && git checkout -q --orphan wake-state-new && git rm -rfq .); fi
cp "$w/state.json" "$w/lead_state.json" "$s/"; cd "$s"; git add state.json lead_state.json; git commit -q -m "Wake: result [skip ci]" || exit 0
git push -q origin HEAD:refs/heads/wake-state
