"""Build a masked, shareable copy of the evaluation. Raw evidence is read, never changed.
usage: build_sanitized_bundle.py <ocr.json from ocr_screenshots.ps1>"""
import base64, getpass, hashlib, json, os, re, shutil, socket, sys, zipfile
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[1]; L = Path(os.environ["LOCALAPPDATA"]) / "ASRLabStudio"; OUT = R / "NOCA-evidence-bundle-v2-sanitized.zip"; STAGE = R / "isolated/bundle-v2-staging"
USER, HOST = getpass.getuser(), socket.gethostname()
# 1. real secrets in use: loaded only to compare, never printed
S = {}
def add(n, v):
    v = v.strip()
    if len(v) >= 12: S[n] = v
add("live dashboard key", (L / "dashboard-windows/dashboard.key").read_text(errors="replace"))
def walk(o, p=""):
    if isinstance(o, dict): [walk(v, p + "." + k) for k, v in o.items()]
    elif isinstance(o, list): [walk(v, p) for v in o]
    elif isinstance(o, str) and re.search(r"token|key|secret|password", p, re.I): add("openclaw" + p, o)
walk(json.loads((L / "openclaw/openclaw.json").read_text(encoding="utf-8-sig")))
add("service token", (R / "target/creds/service-auth-token").read_text()); add("tls key", (R / "target/creds/server-key.pem").read_text().splitlines()[1])
for f in [*(R / "isolated").rglob("*.key"), *(R / "isolated").rglob("service-auth-token")]: add("isolated " + f.relative_to(R / "isolated").as_posix(), f.read_text(errors="replace"))
for f in (R / "target").rglob("service-auth-token"): add(f.relative_to(R).as_posix(), f.read_text(errors="replace"))
# 2. files: an allow-list, so credentials, isolated/, vendor/, downloads/ and controller binaries can never enter
files = [f for f in R.iterdir() if f.suffix in (".md", ".json", ".csv")]
for d in ("evidence", "screenshots", "scripts", "patches", "windows-trials"): files += [f for f in (R / d).rglob("*") if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pid"]
files += [R / p for p in ("agent/agent.toml", "agent/src-build/Dockerfile.eval", "target/Dockerfile", "target/entry.sh")]
MASK = [("user name", re.compile(re.escape(USER), re.I), "<user>"), ("host name", re.compile(re.escape(HOST), re.I), "<host>"),
        ("operator name", re.compile(r'(?<=authorized_by=")[A-Za-z]\w+(?=")'), "<operator>"),
        ("email", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}"), "<email>"), ("GPU id", re.compile(r"GPU-[0-9a-f]{8}-[0-9a-f\-]{27}"), "<gpu-id>"),
        ("private or campus IP", re.compile(r"(?<![\d.])(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|193\.140\.\d{1,3}\.\d{1,3})(?![\d.])"), "<ip>")]
FORBID = {"private key": r"-----BEGIN [A-Z ]*PRIVATE KEY", "bearer value": r"[Bb]earer [A-Za-z0-9._\-]{16,}", "provider token": r"\b(?:ghp_|gho_|github_pat_|sk-|nvapi-|hf_|xox[bp]-|AKIA)[A-Za-z0-9_\-]{12,}",
          "jwt": r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.", "assigned secret": r"(?i)(?:password|secret|api_?key|auth_?token|access_?token)[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9+/_\-]{16,}"}
def leaks(b): return [n for n, v in S.items() if v.encode() in b or base64.b64encode(v.encode()) in b]
# 3. screenshots: OCR text against real secrets (8-character pieces) and credential patterns
norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower()); shots = []
ocr = {x["file"]: x for x in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))}
for f in sorted((R / "screenshots").rglob("*.png")):
    n = f.relative_to(R / "screenshots").as_posix(); t = ocr[n]["en"] + "\n" + ocr[n]["tr"]; hits = []
    for k, v in S.items():
        if any(norm(v)[i:i+8] in norm(t) for i in range(max(1, len(norm(v)) - 7))): hits.append("possible " + k)
    if norm(USER) in norm(t) or norm(HOST) in norm(t): hits.append("user or host name")
    if re.search(r"bearer|password|parola|token|api.?key|access key|eri.im anahtar|[A-Za-z0-9_\-]{24,}", t, re.I): hits.append("credential-like text")
    if leaks(f.read_bytes()) or USER.lower().encode() in f.read_bytes().lower(): hits.append("metadata")
    shots.append({"file": n, "result": "FAIL" if hits else "PASS", "findings": hits, "ocr_characters": len(t)})
report = {"method": "Windows OCR (English and Turkish) on every image, plus a visual review of all unique images", "images": len(shots), "unique_images": len({hashlib.sha256((R / "screenshots" / s["file"]).read_bytes()).hexdigest() for s in shots}),
          "passed": sum(s["result"] == "PASS" for s in shots), "limits": "OCR misreads small text, so it cannot prove absence on its own", "screens": shots}
files = sorted(set(files) - {R / "evidence/screenshot_check.json"})
# 4. mask, check, write
masked, touched, out, bad = Counter(), [], {"evidence/screenshot_check.json": json.dumps(report, indent=1).encode()}, []
for f in files:
    r = f.relative_to(R).as_posix(); b = f.read_bytes()
    if any(p.search(r) for _, p, _ in MASK) or leaks(r.encode()): bad.append(("file name", r))
    if leaks(b): bad.append(("REAL SECRET", r))
    if f.suffix != ".png":
        try: t = b.decode("utf-8")
        except UnicodeDecodeError: t = b.decode("utf-16") if b[:2] in (b"\xff\xfe", b"\xfe\xff") else b.decode("cp1254", "replace")
        t0 = t
        for n, p, to in MASK: t, k = p.subn(to, t); masked[n] += k
        bad += [(n, r) for n, p in FORBID.items() if re.search(p, t)]
        if t != t0: touched.append(r); b = t.encode("utf-8")
        if f.suffix == ".json":
            try: json.loads(f.read_bytes()); ok = True
            except ValueError: ok = False
            if ok: json.loads(b)  # masking must not break valid JSON
    out[r] = b
if bad or report["passed"] != len(shots): print("STOPPED, nothing written:", bad, [s for s in shots if s["result"] == "FAIL"]); sys.exit(1)
out["SANITIZATION.md"] = ("# What was masked\n\nThis bundle is a masked copy. The originals are unchanged on the evaluation machine.\n\n| Item | Replacements |\n|---|---|\n" + "".join(f"| {n} | {masked[n]} |\n" for n, *_ in MASK)
    + f"\n{len(touched)} files were changed by masking, so their checksums differ from the originals:\n\n" + "".join(f"- `{x}`\n" for x in touched)
    + f"\nScreenshots: {report['passed']} of {len(shots)} passed the credential check (`evidence/screenshot_check.json`).\n\nLoopback addresses such as `127.0.0.1:19001` and container-only names were kept. They are needed to follow the tests and cannot be reached from another machine.\n").encode()
shutil.rmtree(STAGE, ignore_errors=True)
for r in out: (STAGE / r).parent.mkdir(parents=True, exist_ok=True); (STAGE / r).write_bytes(out[r])
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for r in sorted(out): z.write(STAGE / r, "NOCA-Evaluation/" + r)
h = hashlib.sha256(OUT.read_bytes()).hexdigest(); Path(str(OUT) + ".sha256").write_text(f"{h}  {OUT.name}\n", encoding="utf-8", newline="\n")
print("masked", dict(masked), "| files changed", len(touched), "| secrets compared", len(S), "| screenshots", f"{report['passed']}/{len(shots)}")
