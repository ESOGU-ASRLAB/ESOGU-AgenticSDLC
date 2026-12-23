"""Verify the NVIDIA EdDSA manifest signature and archive hash of both controller packages."""
import base64, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; d = lambda s: base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
key = R / "vendor/NOCA/security/service-package-signing-public.pub"
for tag in ("v0.0.1", "v0.0.2-dev-v1", "v0.0.2"):
    a = R / f"downloads/{tag}/noca-controllers-linux-x86_64-{tag}.tar.gz"
    m = json.loads(Path(str(a) + ".manifest.json").read_text())
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); (t/"m").write_bytes(f"{m['protected']}.{m['payload']}".encode()); (t/"s").write_bytes(d(m["signature"]))
        p = subprocess.run([sys.argv[1], "pkeyutl", "-verify", "-pubin", "-inkey", str(key), "-rawin", "-in", str(t/"m"), "-sigfile", str(t/"s")], capture_output=True, text=True)
    body = json.loads(d(m["payload"])); h = hashlib.sha256(a.read_bytes()).hexdigest()
    print(tag, "signature:", (p.stdout + p.stderr).strip(), "| header", json.loads(d(m["protected"])), "| hash match:", h == body["artifact"]["sha256"], "| commit", body["build"]["source_commit"])
