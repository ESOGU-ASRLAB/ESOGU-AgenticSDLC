#!/bin/bash
# UX1/UX2 before and after the patches. usage: run_ux_checks.sh <trials> [build...]
cd "$(dirname "$0")/.."; W=$(cygpath -m "$PWD"); export MSYS_NO_PATHCONV=1; T=noca-eval-target:v0.0.2; N=$1; shift; SEC="--cap-drop=ALL --security-opt=no-new-privileges"
docker network inspect noca-w2-int >/dev/null 2>&1 || docker network create --internal noca-w2-int >/dev/null
docker rm -f noca-w2-relay noca-w2-desktop >/dev/null 2>&1
docker run -d --name noca-w2-relay $SEC --memory=128m --entrypoint bash $T -c 'socat TCP-LISTEN:11435,fork,reuseaddr TCP:host.docker.internal:11435 & socat TCP-LISTEN:19101,fork,reuseaddr TCP:host.docker.internal:19101 & wait' >/dev/null
docker network connect --alias relay --alias relay.internal noca-w2-int noca-w2-relay
for b in ${@:-studio-6e72b7b patched-ux2 patched-all}; do
  python -B -X utf8 scripts/run_trial_dashboard.py "$W/isolated/$b" "$W/isolated/windows-trials/ux-$b" 19101 >/dev/null 2>&1 & DP=$!
  docker run -d --name noca-w2-desktop --network noca-w2-int --network-alias target $SEC --memory=4g --cpus=6 --shm-size=1g -e NOCA_SERVICE_AUTH_TOKEN_FILE=/creds/service-auth-token -e NOCA_SERVICE_TLS_CERT_FILE=/creds/server-cert.pem -e NOCA_SERVICE_TLS_KEY_FILE=/creds/server-key.pem -e NOCA_SERVICE_TLS_CA_FILE=/creds/server-cert.pem --mount type=bind,src=$W/target/creds,dst=/creds,readonly $T >/dev/null
  for i in $(seq 60); do docker exec noca-w2-desktop bash -c 'for p in 8000/health/ready 8001/health 8002/health; do curl -s -m 4 -o /dev/null -f --cacert /creds/server-cert.pem -H "Authorization: Bearer $(cat /creds/service-auth-token)" https://localhost:$p || exit 1; done; curl -sf -m 4 -o /dev/null http://127.0.0.1:19101/health' && break; sleep 1; done
  echo "$b ready after ${i}s"; docker exec -i noca-w2-desktop python3 - $b $N < scripts/ux_check_incontainer.py | tee windows-trials/evidence/ux-$b.jsonl
  docker rm -f noca-w2-desktop >/dev/null; kill $DP; wait $DP 2>/dev/null
done
