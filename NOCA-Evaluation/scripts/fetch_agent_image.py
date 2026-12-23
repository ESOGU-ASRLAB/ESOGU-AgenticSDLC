"""Fetch the signed NOCA agent image (linux/amd64) by digest, verify every blob, write an OCI archive."""
import concurrent.futures as cf, hashlib, json, sys, tarfile, time, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[1]; O = R / "downloads/agent-oci"; B = O / "blobs/sha256"; B.mkdir(parents=True, exist_ok=True)
REPO = "nvidia/noca"; INDEX = "c0952d68fcf206e029c875018fc0593133794c9cb8f7a1c2baadc085d22509e8"
def token():
    for n in range(100):
        try: return json.load(urllib.request.urlopen(f"https://ghcr.io/token?scope=repository:{REPO}:pull", timeout=8))["token"]
        except OSError as e: err = e; time.sleep(2)
    raise err
tok = token()
ACC = "application/vnd.oci.image.index.v1+json,application/vnd.docker.distribution.manifest.list.v2+json,application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json"
class NoAuthRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(s, *a):
        r = super().redirect_request(*a); r and r.headers.pop("Authorization", None); return r
op = urllib.request.build_opener(NoAuthRedirect)
def blob(d, kind="blobs"):
    d = d.removeprefix("sha256:"); f = B / d
    if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == d: return f
    for n in range(60):
        try:
            h = hashlib.sha256(); r = op.open(urllib.request.Request(f"https://ghcr.io/v2/{REPO}/{kind}/sha256:{d}", headers={"Authorization": "Bearer " + tok, "Accept": ACC}), timeout=30)
            with f.open("wb") as w:
                while (c := r.read(1 << 20)): h.update(c); w.write(c)
            assert h.hexdigest() == d, "digest mismatch"; return f
        except Exception as e: err = e; time.sleep(2)
    raise err
t = time.time(); idx = json.loads(blob(INDEX, "manifests").read_bytes())
m = next(x for x in idx["manifests"] if x["platform"]["architecture"] == "amd64" and x["platform"]["os"] == "linux")
man = json.loads(blob(m["digest"], "manifests").read_bytes()); todo = [man["config"], *man["layers"]]
print("layers", len(man["layers"]), "MiB", round(sum(x["size"] for x in todo) / 2**20), flush=True)
with cf.ThreadPoolExecutor(6) as p: list(p.map(lambda x: blob(x["digest"]), todo))
(O / "oci-layout").write_text('{"imageLayoutVersion":"1.0.0"}')
desc = {k: m[k] for k in ("mediaType", "digest", "size")}; desc["annotations"] = {"io.containerd.image.name": "noca-agent:v0.0.2-dev-v1", "org.opencontainers.image.ref.name": "v0.0.2-dev-v1"}
(O / "index.json").write_text(json.dumps({"schemaVersion": 2, "mediaType": "application/vnd.oci.image.index.v1+json", "manifests": [desc]}))
with tarfile.open(R / "downloads/agent.tar", "w") as tf:
    for f in [O / "oci-layout", O / "index.json", *[B / x["digest"][7:] for x in (m, *todo)]]: tf.add(f, f.relative_to(O).as_posix())
print("verified", m["digest"], "in", round(time.time() - t), "s")
