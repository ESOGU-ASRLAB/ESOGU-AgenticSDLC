# Installation and reproduction guide

For a Windows workstation that already runs ASRLab Studio. Run the commands in Git Bash from `NOCA-Evaluation`. Nothing here installs system software or changes the two ASRLab repositories.

## Pinned versions

| Component | Version | Verification |
|---|---|---|
| NOCA | v0.0.2-dev-v1, commit `ae9ed5d1` | tag commit |
| Linux controllers | SHA-256 `7fd74cfd…1336` | NVIDIA Ed25519 manifest signature and hash |
| Agent image | `sha256:c0952d68…09e8` | Cosign with NVIDIA's key, using NOCA's own options |
| Cosign | 3.1.3 | published checksum |
| Local model | `qwen4:35b-a3b-q4_K_M`, digest `2590105c` | already installed |

v0.0.1 is the only stable release. It was not used because it has no handling for open-weight models. That support first appears in v0.0.2-dev-v1, a pre-release.

## Steps

1. **Start Docker Desktop.** Containers with a restart policy will start too.
2. **Get NOCA and the release files.** Clone `https://github.com/NVIDIA/NOCA` into `vendor/NOCA`. Download the controller archive and its `.manifest.json` into `downloads/<tag>/`, and Cosign into `downloads/cosign/`.
3. **Verify signatures.**
   ```bash
   python -B scripts/verify_controllers.py "$(cygpath -w "$(command -v openssl)")"
   export COSIGN_REPOSITORY=ghcr.io/nvidia/noca/signatures
   downloads/cosign/cosign.exe verify --key vendor/NOCA/security/cosign.pub \
     --new-bundle-format=false --insecure-ignore-tlog \
     ghcr.io/nvidia/noca@sha256:c0952d68fcf206e029c875018fc0593133794c9cb8f7a1c2baadc085d22509e8
   ```
4. **Unpack the controllers** into `target/controllers/` and create throwaway credentials in `target/creds/`: a self-signed certificate for `target`, `localhost` and `127.0.0.1`, and a random token.
5. **Build the two images.**
   ```bash
   docker build -t noca-eval-target:v0.0.2-dev-v1 target
   docker build -f agent/src-build/Dockerfile.eval -t noca-eval-agent:src-ae9ed5d agent/src-build
   ```
   To use NVIDIA's signed agent image instead, set `NOCA_AGENT_IMAGE` to its digest before running `stack.sh`.
6. **Export the test copies** of the ASRLab sources with `git archive` into `isolated/`.
7. **Start the evaluation services.**
   ```bash
   powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start_eval_ollama.ps1
   python -B -X utf8 scripts/run_isolated_dashboard.py &
   bash scripts/stack.sh up
   docker exec -i noca-eval-desktop bash -s < scripts/desktop_probe.sh
   ```

## Run the tests

| What | Command |
|---|---|
| ASRLab suites on Windows | `python -B scripts/run_baseline.py 8` |
| One ASRLab suite on Linux | `bash scripts/run_linux_suite.sh agenticsdlc test_native_platform` |
| Deterministic checks | `python -B -X utf8 scripts/deterministic_checks.py` |
| NOCA controllers, scripted | `python -B -X utf8 scripts/noca_ui_tests.py 1` |
| NOCA native agent, one task | `python -B -X utf8 scripts/run_native.py <id> 330 "<task>"` |
| Rebuild the result files | `python -B -X utf8 scripts/build_results.py` |

The scripted UI tests also need the external Chrome and `noca-eval-controllers` container started as in `scripts/controllers_entry.sh`.

## Remove everything

```bash
bash scripts/stack.sh down
docker volume rm noca-eval-state
docker image rm noca-eval-target:v0.0.2-dev-v1 noca-eval-agent:src-ae9ed5d
```
Then stop the evaluation Ollama and dashboard by the process IDs in `evidence/*.pid`, and delete `NOCA-Evaluation`.

## Official deployment (needs approval)

NVIDIA's supported Windows route is the Linux CLI inside Ubuntu on WSL2, with OpenShell started by `noca gateway start`. It needs `wsl --install -d Ubuntu` from an administrator PowerShell, possibly a restart, and then Docker access, Cosign and `lsof` inside Ubuntu. It also needs a separate Ubuntu X11 desktop as the target.

NOCA's own requirements page adds a warning: with the current packages, a Linux operator cannot complete managed controller deployment to a Linux target. Check that this is fixed before investing in the WSL2 route.
