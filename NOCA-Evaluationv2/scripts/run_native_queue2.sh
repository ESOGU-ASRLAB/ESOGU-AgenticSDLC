#!/bin/bash
# Repeat trials plus anything the first queue did not finish. Start only after queue 1 ended; strictly sequential.
cd "$(dirname "$0")/.."; U=http://127.0.0.1:19101
r(){ [ -e "evidence/native/$1.status.json" ] && { echo "skip $1"; return; }; python -B -X utf8 scripts/run_native.py "$@" | head -c 300; echo; }
eval "$(grep '^S=' scripts/run_native_queue.sh)"
while IFS= read -r l; do eval "$l"; done < <(grep '^r ' scripts/run_native_queue.sh)
C=$(grep '^r chat-1' scripts/run_native_queue.sh)
eval "${C/chat-1/chat-2}"; eval "${C/chat-1/chat-3}"
echo ALLDONE
