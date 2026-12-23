#!/bin/bash
# usage: stack.sh up|down|agent <noca-agent args...>
cd "$(dirname "$0")/.."; W=$(cygpath -m "$PWD"); export MSYS_NO_PATHCONV=1; D="docker --context desktop-linux"
IMG=${NOCA_AGENT_IMAGE:-noca-eval-agent:src-ae9ed5d}; TGT=noca-eval-target:v0.0.2-dev-v1
SEC="--cap-drop=ALL --security-opt=no-new-privileges"
case $1 in
up)
  $D network create --internal noca-eval-int >/dev/null; $D volume create noca-eval-state >/dev/null
  $D run -d --rm --name noca-eval-relay $SEC --memory=128m --entrypoint bash $TGT -c 'socat TCP-LISTEN:11435,fork,reuseaddr TCP:host.docker.internal:11435 & socat TCP-LISTEN:19101,fork,reuseaddr TCP:host.docker.internal:19101 & wait' >/dev/null
  $D network connect --alias relay --alias relay.internal noca-eval-int noca-eval-relay
  $D run -d --rm --name noca-eval-desktop --network noca-eval-int --network-alias target $SEC --memory=4g --cpus=6 --shm-size=1g \
    -e NOCA_SERVICE_AUTH_TOKEN_FILE=/creds/service-auth-token -e NOCA_SERVICE_TLS_CERT_FILE=/creds/server-cert.pem -e NOCA_SERVICE_TLS_KEY_FILE=/creds/server-key.pem -e NOCA_SERVICE_TLS_CA_FILE=/creds/server-cert.pem \
    --mount type=bind,src=$W/target/creds,dst=/creds,readonly $TGT >/dev/null; $D ps --filter name=noca-eval --format '{{.Names}} {{.Status}}' ;;
down) $D stop -t 3 noca-eval-desktop noca-eval-relay; $D network rm noca-eval-int ;;
agent) shift; export NOCA_AGENT_SERVICES__AUTH_TOKEN="$(tr -d '\r\n' < target/creds/service-auth-token)"
  $D run --rm ${NOCA_RUN_NAME:+--name $NOCA_RUN_NAME} --init --read-only --tmpfs /tmp --network noca-eval-int $SEC --memory=3g -e NOCA_AGENT_SERVICES__AUTH_TOKEN \
    --mount type=bind,src=$W/agent/agent.toml,dst=/config/agent.toml,readonly --mount type=bind,src=$W/target/creds/server-cert.pem,dst=/creds/server-cert.pem,readonly \
    --mount type=volume,src=noca-eval-state,dst=/var/lib/noca $IMG --config /config/agent.toml "$@" ;;
esac
