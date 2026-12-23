"""Tiny client for the signed NOCA controllers. Every call is appended to an audit log (no credentials)."""
import json, ssl, time, urllib.error, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[1]
_ctx = ssl.create_default_context(cafile=str(R / "target/creds/server-cert.pem"))
_tok = (R / "target/creds/service-auth-token").read_text().strip()
class Noca:
    def __init__(s, log): s.log = open(R / "evidence" / log, "w", encoding="utf-8"); s.calls = 0; s.sid = None
    def __call__(s, path, body=None, port=18001, **kw):
        body = {**({"session_id": s.sid} if s.sid and port == 18001 else {}), **(body or {}), **kw}
        t = time.perf_counter(); s.calls += 1
        q = urllib.request.Request(f"https://127.0.0.1:{port}{path}", json.dumps(body).encode(), {"Authorization": "Bearer " + _tok, "Content-Type": "application/json"})
        try: r = urllib.request.urlopen(q, timeout=90, context=_ctx); st, raw = r.status, r.read()
        except urllib.error.HTTPError as e: st, raw = e.code, e.read()
        try: d = json.loads(raw)
        except ValueError: d = {"raw": raw[:500].decode("utf-8", "replace")}
        s.log.write(json.dumps({"n": s.calls, "t": time.strftime("%FT%TZ", time.gmtime()), "ms": round((time.perf_counter()-t)*1000), "path": path, "body": body, "status": st, "response": json.dumps(d, ensure_ascii=False)[:600]}, ensure_ascii=False) + "\n"); s.log.flush()
        return st, d
