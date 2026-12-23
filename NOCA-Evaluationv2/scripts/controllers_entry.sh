#!/bin/bash
# Signed browser + terminal controllers. The browser is an external Chrome reached over CDP.
export HOME=/tmp NOCA_SERVICE_AUTH_TOKEN_FILE=/creds/service-auth-token NOCA_SERVICE_TLS_CERT_FILE=/creds/server-cert.pem NOCA_SERVICE_TLS_KEY_FILE=/creds/server-key.pem NOCA_SERVICE_AUTH_PUBLIC_DOCS=false BROWSER_CDP_URL=http://127.0.0.1:9333
cd /tmp
python3 - <<'PY' &
import asyncio
async def pipe(r, w):
    try:
        while (b := await r.read(65536)): w.write(b); await w.drain()
    except OSError: pass
    finally: w.close()
async def handle(r, w):
    r2, w2 = await asyncio.open_connection("host.docker.internal", 9333); await asyncio.gather(pipe(r, w2), pipe(r2, w))
async def main():
    async with await asyncio.start_server(handle, "127.0.0.1", 9333) as s: await s.serve_forever()
asyncio.run(main())
PY
/noca/browser_controller > /tmp/b.log 2>&1 & /noca/terminal_controller > /tmp/t.log 2>&1 & wait
