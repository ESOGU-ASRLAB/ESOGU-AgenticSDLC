"""Download the signed v0.0.2 agent image (linux/amd64) in parallel ranges. Every blob is checked against the digest chain
index (Cosign-verified) -> platform manifest -> layers. Writes an OCI archive for `docker load`."""
import concurrent.futures as cf, hashlib, json, tarfile, time, urllib.request
from pathlib import Path
R = Path(__file__).resolve().parents[1]; O = R / "downloads/agent-oci-v002"; B = O / "blobs/sha256"; B.mkdir(parents=True, exist_ok=True)
INDEX = "b72c5ddfa7b297011f1c03fcdd43031c3ace462cb6cf85ee9b65a001ecd6596f"; H = "https://ghcr.io/v2/nvidia/noca"; C = 4 << 20
class NoAuth(urllib.request.HTTPRedirectHandler):
    def redirect_request(s, *a):
        r = super().redirect_request(*a); r and r.headers.pop("Authorization", None); return r
op = urllib.request.build_opener(NoAuth); tok = [None, 0]
def token():
    if time.time() > tok[1]: tok[0] = json.load(urllib.request.urlopen("https://ghcr.io/token?scope=repository:nvidia/noca:pull", timeout=20))["token"]; tok[1] = time.time() + 200
    return tok[0]
def get(url, rng=None):
    for n in range(60):
        try:
            h = {"Authorization": "Bearer " + token(), "Accept": "application/vnd.oci.image.index.v1+json,application/vnd.oci.image.manifest.v1+json"}
            if rng: h["Range"] = f"bytes={rng[0]}-{rng[1]}"
            d = op.open(urllib.request.Request(url, headers=h), timeout=25).read()
            if not rng or len(d) == rng[1] - rng[0] + 1: return d
        except OSError as e: err = e
        time.sleep(1)
    raise RuntimeError(url)
def save(dig, data): assert hashlib.sha256(data).hexdigest() == dig, "digest mismatch " + dig; (B / dig).write_bytes(data); return data
idx = json.loads(save(INDEX, get(f"{H}/manifests/sha256:{INDEX}"))); m = next(x for x in idx["manifests"] if x["platform"]["architecture"] == "amd64")
man = json.loads(save(m["digest"][7:], get(f"{H}/manifests/{m['digest']}"))); todo = {x["digest"][7:]: x["size"] for x in [man["config"], *man["layers"]]}
with cf.ThreadPoolExecutor(10) as p:
    for dig, size in todo.items():
        if (B / dig).exists() and hashlib.sha256((B / dig).read_bytes()).hexdigest() == dig: continue
        save(dig, b"".join(p.map(lambda a: get(f"{H}/blobs/sha256:{dig}", (a, min(a + C, size) - 1)), range(0, size, C)))); print("ok", dig[:12], size >> 20, "MiB", flush=True)
(O / "oci-layout").write_text('{"imageLayoutVersion":"1.0.0"}'); desc = {k: m[k] for k in ("mediaType", "digest", "size")}
desc["annotations"] = {"io.containerd.image.name": "docker.io/library/noca-agent-signed:v0.0.2", "org.opencontainers.image.ref.name": "v0.0.2"}
(O / "index.json").write_text(json.dumps({"schemaVersion": 2, "mediaType": "application/vnd.oci.image.index.v1+json", "manifests": [desc]}))
with tarfile.open(R / "downloads/agent-v002.tar", "w") as t:
    for f in [O / "oci-layout", O / "index.json", B / m["digest"][7:], *[B / d for d in todo]]: t.add(f, f.relative_to(O).as_posix())
print("VERIFIED", m["digest"])
