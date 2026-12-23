#!/bin/bash
# usage: run_linux_suite.sh <tree> <suite|ported>; one offline, disposable Linux container per suite
cd "$(dirname "$0")/.."; W=$(cygpath -m "$PWD"); export MSYS_NO_PATHCONV=1; t=$1 s=$2
[ $s = ported ] && a="discover -s tests/ported -v" || a="tests.$s -v"; L=evidence/baseline-linux/${t}__$s.log
timeout 100 docker --context desktop-linux run --rm --pull=never --network=none --cap-drop=ALL --security-opt=no-new-privileges --user 1000:1000 --cpus=3 --memory=2g -e HOME=/tmp/home --mount type=bind,src=$W/isolated/$t,dst=/src,readonly --entrypoint bash openclaw-sandbox:2026.11.13-trixie -c "mkdir -p /tmp/home /tmp/work; cp -r /src/. /tmp/work/; cd /tmp/work; df -h /tmp | tail -1; python3 -B -m unittest $a" > $L 2>&1
echo "$t $s exit=$? | $(grep -E '^Ran ' $L) | $(grep -E '^(OK|FAILED)' $L)"
