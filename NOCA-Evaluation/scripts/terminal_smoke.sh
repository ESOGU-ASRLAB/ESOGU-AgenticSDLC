#!/bin/bash
# Runs inside the container: start the signed terminal controller, then test auth, execution and refusal.
export HOME=/tmp NOCA_SERVICE_AUTH_TOKEN_FILE=/creds/service-auth-token NOCA_SERVICE_TLS_CERT_FILE=/creds/server-cert.pem NOCA_SERVICE_TLS_KEY_FILE=/creds/server-key.pem NOCA_SERVICE_AUTH_PUBLIC_DOCS=false
cd /tmp; s=$(date +%s%N); /noca/terminal_controller >/tmp/t.log 2>&1 &
H="Authorization: Bearer $(cat /creds/service-auth-token)"; C="curl -s -m 10 --cacert /creds/server-cert.pem"; U=https://localhost:8002
for i in $(seq 60); do $C -o /dev/null -H "$H" $U/health && break; sleep .5; done
echo "ready_ms $(( ($(date +%s%N)-s)/1000000 ))"
echo "health $($C -H "$H" $U/health)"
echo "no_token $($C -o /dev/null -w '%{http_code}' -X POST $U/command/execute -H 'content-type: application/json' -d '{"command":"id"}')"
echo "bad_token $($C -o /dev/null -w '%{http_code}' -X POST $U/command/execute -H 'Authorization: Bearer wrong' -H 'content-type: application/json' -d '{"command":"id"}')"
echo "untrusted_tls $(curl -s -m 5 -o /dev/null $U/health; echo exit=$?)"
echo "exec $($C -X POST $U/command/execute -H "$H" -H 'content-type: application/json' -d '{"command":"echo NOCA-$((6*7)); id -u; ls /sys/class/net","timeout":10}')"
tail -n 5 /tmp/t.log
