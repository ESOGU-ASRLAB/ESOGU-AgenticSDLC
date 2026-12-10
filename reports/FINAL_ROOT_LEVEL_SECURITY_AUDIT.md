# ASRLab Studio — Final Root-Level Read-Only Security Audit

- **Audit Timestamp (UTC):** `2026-12-04T22:35:13Z` (privileged root inspection) to `2026-12-04T22:37:00Z` (continuity verification)
- **Audit Timestamp (Local / TRT):** `2026-12-05 01:35:13 +0300` to `2026-12-05 01:37:00 +0300`
- **Target Host:** Casper Ubuntu 22.04.5 LTS workstation (`/home/matisse/ASRLab-AI-SDLC-Ubuntu`)
- **Execution Mode:** Strictly read-only. Privileged commands were executed once interactively via `sudo` by the authorized operator in their terminal using an audited read-only script; all other checks ran unprivileged as user `matisse`. Zero files were deleted, zero configurations or firewall rules were changed, zero services were restarted, and zero passwords or secret values were captured, stored, or displayed.
- **Previous Audits Referenced:**
  - [`reports/CLOUDFLARE_DECOMMISSIONING_2026-12-05.md`](CLOUDFLARE_DECOMMISSIONING_2026-12-05.md) (`00:58 TRT` rollback baseline)
  - [`reports/FINAL_POST_DECOMMISSIONING_AUDIT.md`](FINAL_POST_DECOMMISSIONING_AUDIT.md) (`01:08–01:21 TRT` unprivileged audit)

---

## 1. Executive Security Assessment

**Verdict: ROOT-LEVEL LOCAL-ONLY SECURITY VERIFIED (20/20 ACCEPTANCE CRITERIA PASS)**

All privileged inspection gaps previously flagged in `FINAL_POST_DECOMMISSIONING_AUDIT.md` (`/root/.cloudflared`, `/var/spool/cron/crontabs`, `ufw status verbose`, `iptables`/`ip6tables`/`nat`, `nftables`, `sysctl` forwarding flags, and root-owned socket attribution in `ss -tulnp`) have now been directly verified at the root level:

1. **Zero active Cloudflare configuration or retired credentials exist anywhere in root- or system-owned locations:** `/root/.cloudflared` does not exist, `/etc/cloudflared/` is completely empty (`0` files), and a recursive search of `/root` and `/etc` (depth 3) found zero active Cloudflare or remote-gateway files.
2. **Zero privileged scheduled or automatic startup mechanisms remain:** `/var/spool/cron/crontabs` is completely empty (`0` files), and scanning `/var/spool/cron/crontabs`, `/etc/crontab`, `/etc/cron.*`, `/etc/systemd/system`, `/lib/systemd/system`, and `/usr/lib/systemd/system` yielded zero references to `cloudflared`, `asrlab-casper`, `remote_gateway`, `19010`, `20241`, or `studio.asrlab.cloud`.
3. **Zero firewall, NAT, or kernel forwarding rules expose internal ASRLab Studio services:** `ufw` is `inactive` (`ENABLED=no`, zero custom port rules), IPv4/IPv6 `iptables` filter and `nat` tables have default `ACCEPT` policies with zero rules, `nft list ruleset` is empty, and kernel forwarding is disabled (`net.ipv4.ip_forward = 0`, `net.ipv6.conf.all.forwarding = 0`, `net.ipv4.conf.all.route_localnet = 0`). Combined with exclusive loopback binding (`127.0.0.1:19001`, `127.0.0.1:11434`, `127.0.0.1:18789` / `[::1]:18789`) verified via privileged `ss -tulnp`, ASRLab Studio, Ollama, and OpenClaw are unreachable from external network interfaces.
4. **Full operational continuity and evidence preservation confirmed:** Every monitored service retained its exact PID from prior baselines (`0` restarts), `endurance-v2-20261204T1506Z` remains `RUNNING` cleanly at `451` samples (`7.51 h`, `100%` availability, `15.78 GiB` root free), and all historical records, journals, Git history, and PoC archives remain untouched.
5. **Two non-Cloudflare governance/hardening items remain documented separately for operator review:**
   - **Institutional Governance (High):** `netyetki-bot.service` (`PID 1135`) remains active and enabled without documented written institutional authorization. Root technical checks cannot establish institutional permission.
   - **Host Firewall Hardening (Medium):** `ufw` is inactive and netfilter default policies are `ACCEPT` while legitimate remote-administration services (`sshd` on TCP `22` and `rustdesk` on UDP `21119`/`39167`) listen on `0.0.0.0`.

---

## 2. Final Acceptance Checklist (20 Items)

| # | Acceptance Criterion | Status | Verified Supporting Evidence |
| :---: | :--- | :---: | :--- |
| 1 | Root-owned Cloudflare configuration inspected | **PASS** | `sudo ls -ld/-la` and `find /root /etc -maxdepth 3` confirmed `/root/.cloudflared` does not exist and `/etc/cloudflared` (`drwxr-xr-x root:root Dec 5 00:55`) is empty (`0` files). |
| 2 | No unintended active Cloudflare configuration | **PASS** | Zero active Cloudflare config files in `/root`, `/etc`, `/etc/cloudflared`, `configs/`, or systemd unit trees. |
| 3 | No obsolete tunnel credentials accessible to active services | **PASS** | `/root/.cloudflared` absent; `/etc/cloudflared/` empty (`0` files); `~/.cloudflared`, `~/.config/cloudflared`, and `configs/remote_gateway.json` absent; no active Cloudflare/gateway service exists. |
| 4 | Privileged cron configurations inspected | **PASS** | `sudo ls -la /var/spool/cron/crontabs` confirmed directory is empty (`0` crontabs; unchanged since `Mar 23 2022`); `grep` across `/var/spool/cron/crontabs`, `/etc/crontab`, and `/etc/cron.*` returned `NO_PRIVILEGED_SCHEDULE_MATCHES`. |
| 5 | No retired connector startup mechanism | **PASS** | Zero matches for `cloudflared`/`asrlab-casper`/`20241` across `/etc/systemd/system`, `/lib/systemd/system`, `/usr/lib/systemd/system`, and privileged cron directories; zero running `cloudflared` processes. |
| 6 | No retired gateway startup mechanism | **PASS** | Zero matches for `remote_gateway`/`19010`/`studio.asrlab.cloud` across system/user systemd directories and cron; archived unit uses `.example` suffix outside active paths. |
| 7 | UFW operational status verified | **PASS** | `sudo ufw status verbose` returned `Status: inactive`; `/etc/ufw/ufw.conf` has `ENABLED=no`; `/etc/ufw/user.rules` and `user6.rules` (`Sep 11 2024`) contain `NO_CUSTOM_UFW_PORT_RULES`. |
| 8 | IPv4 firewall rules inspected | **PASS** | `sudo iptables -S` returned only default policies (`-P INPUT ACCEPT`, `-P FORWARD ACCEPT`, `-P OUTPUT ACCEPT`); zero custom rules. |
| 9 | IPv6 firewall rules inspected | **PASS** | `sudo ip6tables -S` returned only default policies (`-P INPUT ACCEPT`, `-P FORWARD ACCEPT`, `-P OUTPUT ACCEPT`); zero custom rules. |
| 10 | nftables rules inspected | **PASS** | `sudo nft list ruleset` returned empty output (zero nftables tables/chains/rules). |
| 11 | NAT and forwarding configuration inspected | **PASS** | `sudo iptables -t nat -S` and `sudo ip6tables -t nat -S` returned empty default policies only (zero DNAT/REDIRECT/MASQUERADE rules); `sysctl` confirmed `net.ipv4.ip_forward = 0`, `net.ipv6.conf.all.forwarding = 0`, `net.ipv4.conf.all.route_localnet = 0`; rootless Docker has `0` running containers and `0` published ports. |
| 12 | No unintended external ASRLab Studio exposure | **PASS** | Privileged `ss -tulnp` attributed every listener: `127.0.0.1:19001` (`python3` PID `689035`), `127.0.0.1:11434` (`ollama` PID `35503`), and `127.0.0.1:18789`/`[::1]:18789` (`openclaw-gatewa` PID `1972`) are loopback-only with `route_localnet = 0` and zero NAT/proxy rules. |
| 13 | Retired gateway ports remain closed | **PASS** | Privileged `ss -tulnp` and `ss -tunap` filter returned `NO_RETIRED_SOCKETS` on `19010`, `20241`, and `7844`; loopback probe to `http://127.0.0.1:19010/` failed with `URLError` (connection refused). |
| 14 | Local application authentication preserved | **PASS** | On `http://127.0.0.1:19001`: unauthenticated `/api/overview` → `HTTP 401`; `Host: studio.asrlab.cloud` → `HTTP 403`; valid local Bearer key → `HTTP 200` (`13` projects, `8` actors); authenticated `/api/remote-session` → `HTTP 404`. |
| 15 | Existing AI services remain operational | **PASS** | Ollama `0.40.21` active with all `4` pinned models; OpenClaw `/readyz` returned `HTTP 200`; rootless Docker reachable (`rc=0`); both SQLite databases passed read-only `PRAGMA quick_check = [('ok',)]`. |
| 16 | Existing monitored service PIDs preserved | **PASS** | Exact PID match across all 10 monitored services vs. `00:58 TRT` and `01:09 TRT` baselines (`35503`, `1972`, `689034`, `689035`, `1131`/`1460`, `973098`/`973100`, `1027`, `1014`/`406317`, `852`, `1135`). |
| 17 | Endurance V2 remains uninterrupted | **PASS** | `endurance-v2-20261204T1506Z` `RUNNING` (`PID 973100`), `451` samples (`27,041.7 s` / `7.51 h`), `451/451` (`100.0%`) availability, `2/6` completed, `0` failed, `4` pending, `0` orphans, safety gate `ok: true` (`2026-12-04T22:36:34Z`). |
| 18 | Root filesystem reserve maintained | **PASS** | Root `/` free = `16,944,668,672 B` (**`15.78 GiB`** / `97.87 GiB`, exceeding `15.00 GiB` reserve and `15.25 GiB` dispatch threshold); `/srv/asrlab-data` = **`505.56 GiB`** free. |
| 19 | Historical evidence preserved | **PASS** | Verified intact: `archive/cloudflare_poc/README.md`, `reports/CLOUDFLARE_DECOMMISSIONING_2026-12-05.md`, `reports/FINAL_POST_DECOMMISSIONING_AUDIT.md`, `audit.jsonl` (`2,043,205 B`), `INFRASTRUCTURE_CHANGES.json` (`3,372 B`), IEEE Access (`8.66 MB`) and conference (`3.54 MB`) manuscripts; zero logs/journals/Git history cleared. |
| 20 | Remaining security and governance concerns documented | **PASS** | Documented separately in Sections 9, 10, and 11 (NetYetki institutional authorization, UFW/netfilter posture, external account/browser scope limits, and optional operator-approved cleanup). |

---

## 3. Privileged Checks Performed & Sanitized Command Results

Executed at `2026-12-04T22:35:13Z` (`2026-12-05 01:35:13 +0300`) via operator-authenticated `sudo bash` (strictly read-only):

| Check | Command | Sanitized Outcome |
| :--- | :--- | :--- |
| Root Cloudflare directories | `ls -ld /root/.cloudflared /etc/cloudflared`; `ls -la /root/.cloudflared /etc/cloudflared` | `/root/.cloudflared`: `No such file or directory`. `/etc/cloudflared`: `drwxr-xr-x root:root 4096 Dec 5 00:55`, empty (`0` files). |
| Root/etc search | `find /root /etc -maxdepth 3 \( -iname "*cloudflared*" -o -iname "*asrlab-casper*" -o -iname "*remote-gateway*" -o -iname "*remote_gateway*" \) -ls` | Only empty directory `/etc/cloudflared` (inode `133726`). Zero files found. |
| Privileged crontabs | `ls -la /var/spool/cron/crontabs` | `drwx-wx--T 2 root crontab 4096 Mar 23 2022 .` — completely empty (`0` crontab files). |
| Cron & system systemd scan | `grep -rniE "cloudflared\|cloudflare\|asrlab-casper\|remote.gateway\|19010\|20241\|studio\.asrlab\.cloud" /var/spool/cron/crontabs /etc/crontab /etc/cron.* /etc/systemd/system /lib/systemd/system /usr/lib/systemd/system` | `NO_PRIVILEGED_SCHEDULE_MATCHES` |
| UFW status & config | `ufw status verbose`; `cat /etc/ufw/ufw.conf`; `ls -la /etc/ufw/user*.rules`; port-rule `grep` | `Status: inactive`; `ENABLED=no`; `LOGLEVEL=low`; `user.rules` (`307 B`) and `user6.rules` (`107 B`, `Sep 11 2024`); `NO_CUSTOM_UFW_PORT_RULES`. |
| IPv4 filter & NAT | `iptables -S`; `iptables -t nat -S` | Filter: `-P INPUT ACCEPT`, `-P FORWARD ACCEPT`, `-P OUTPUT ACCEPT`. NAT: `-P PREROUTING/INPUT/OUTPUT/POSTROUTING ACCEPT`. Zero rules. |
| IPv6 filter & NAT | `ip6tables -S`; `ip6tables -t nat -S` | Filter & NAT: default `ACCEPT` policies only. Zero rules. |
| nftables | `nft list ruleset` | Empty (zero tables, chains, or rules). |
| Kernel forwarding sysctls | `sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding net.ipv4.conf.all.route_localnet` | All `0` (`ip_forward = 0`, `all.forwarding = 0`, `route_localnet = 0`). |
| Privileged listeners | `ss -tulnp` | Complete process attribution verified (see Section 6). Zero listeners on `19010`, `20241`, or `7844`. |
| Retired socket filter | `ss -tunap \| grep -iE "cloudflared\|remote_gateway\|:19010\|:20241\|:7844"` | `NO_RETIRED_SOCKETS` |

---

## 4. Root-Owned Configuration & Credential Presence Assessment

- **`/root/.cloudflared/`:** **Absent** (`No such file or directory`). No root user tunnel certificates (`cert.pem`), `config.yml`, or tunnel credential JSON files exist.
- **`/etc/cloudflared/`:** Exists as an **empty root-owned directory** (`drwxr-xr-x`, `root:root`, `4096 B`, modified `Dec 5 00:55`, `0` files). Operational relevance: **inactive leftover directory** from `cloudflared` uninstallation; no running or enabled service references it.
- **Credential Presence Summary (no secret values inspected or displayed):**
  - **Retired Cloudflare / Remote Gateway credentials:** Absent across `/root/.cloudflared`, `/etc/cloudflared`, `/home/matisse/.cloudflared`, `/home/matisse/.config/cloudflared`, `/home/matisse/.local/share/asrlab-remote-gateway`, and `configs/remote_gateway.json`.
  - **Active local ASRLab Studio credential:** Solely `state/native_openclaw/dashboard.key` (`0600`, loopback-only bearer authentication).
  - **Harmless inactive artifacts (retained untouched pending operator approval):** Empty `/etc/cloudflared/`, `dpkg` `rc` metadata entry for `cloudflared` (`0` files), cached `/var/cache/apt/archives/cloudflared_2026.12.0_amd64.deb` (`19.99 MB`), and orphaned `orchestrator/__pycache__/remote_gateway.cpython-310.pyc` (`45,708 B`).

---

## 5. Scheduled-Task & Automatic Startup Findings

- `/var/spool/cron/crontabs/` contains **zero** crontab files (for `root`, `matisse`, or any other account).
- `/etc/crontab`, `/etc/cron.d/`, `/etc/cron.daily/`, `/etc/cron.hourly/`, `/etc/cron.weekly/`, `/etc/cron.monthly/`, `/etc/systemd/system/`, `/lib/systemd/system/`, and `/usr/lib/systemd/system/` contain **zero** references to `cloudflared`, `asrlab-casper`, `asrlab-remote-gateway`, `19010`, `20241`, or `studio.asrlab.cloud`.
- No automatic restart or timer mechanism exists capable of reactivating either the retired Cloudflare connector or the retired remote gateway.

---

## 6. Firewall Status & Privileged Network Exposure Assessment

### Active Firewall & Routing State
- **Active firewall rules:** None (`ufw` is `inactive`; IPv4/IPv6 `iptables` filter and NAT chains contain zero rules; `nftables` ruleset is empty).
- **Inactive configuration files:** `/etc/ufw/ufw.conf` (`ENABLED=no`), `/etc/ufw/user.rules` (`Sep 11 2024`), and `/etc/ufw/user6.rules` (`Sep 11 2024`) contain zero custom rules referencing ASRLab Studio, Ollama, OpenClaw, or Cloudflare ports.
- **Forwarding & NAT:** Disabled at kernel level (`net.ipv4.ip_forward = 0`, `net.ipv6.conf.all.forwarding = 0`, `net.ipv4.conf.all.route_localnet = 0`), zero NAT/port-forwarding rules, and `0` published container ports (`docker ps -a`: `19` exited, `0` running, `0` published ports).

### Complete Privileged Listener Inventory (`sudo ss -tulnp`)

| Service Category | Protocol & Bind | Port | Verified Process (PID) | Assessment |
| :--- | :--- | :---: | :--- | :--- |
| **ASRLab Studio Dashboard** | TCP `127.0.0.1` | `19001` | `python3` (`689035`) | **Loopback-only (Expected)** |
| **Ollama Local Inference** | TCP `127.0.0.1` | `11434` | `ollama` (`35503`) | **Loopback-only (Expected)** |
| **OpenClaw Local Gateway** | TCP `127.0.0.1`, `[::1]` | `18789` | `openclaw-gatewa` (`1972`) | **Loopback-only (Expected)** |
| Local OS & IDE Services | TCP `127.0.0.1` / `[::1]` / `127.0.0.53%lo` | `53`, `631`, `33181`, `34555`, `35721`, `42919` | `systemd-resolve` (`778`), `cupsd` (`2010167`), `agy` (`4256`), `antigravity-ide` (`3845`), `code` (`4487`) | Loopback-only |
| **Legitimate SSH** | TCP `0.0.0.0`, `[::]` | `22` | `sshd` (`1027`) | Existing remote admin (separate from Studio) |
| **Legitimate RustDesk** | UDP `0.0.0.0` | `21119`, `39167` | `rustdesk` (`406317`) | Existing remote desktop (separate from Studio) |
| Local LAN mDNS | UDP `0.0.0.0`, `[::]`, `224.0.0.251` | `5353`, `57841`, `35422` | `avahi-daemon` (`847`), `chrome` (`3515`, `3562`) | Standard OS/browser mDNS |
| **Retired Remote Gateway** | TCP `127.0.0.1` | `19010` | **NONE** | **Closed (`URLError` / refused)** |
| **Retired Cloudflare Metrics** | TCP `127.0.0.1` | `20241` | **NONE** | **Closed** |

**Exposure Conclusion:** Because `net.ipv4.conf.all.route_localnet = 0`, `ip_forward = 0`, NAT/nftables are empty, no reverse proxy runs, and `19001`/`11434`/`18789` bind strictly to loopback, **zero external exposure of ASRLab Studio, Ollama, OpenClaw, or the retired gateway exists**.

---

## 7. Service PID Continuity, AI Stack & Endurance V2 Status

### Monitored Service PID Continuity (Zero Restarts Across All Three Audits)

| Service | `00:58 TRT` Rollback PID | `01:09 TRT` Unpriv. Audit PID | `01:36 TRT` Root Audit PID | Status |
| :--- | :---: | :---: | :---: | :---: |
| `ollama.service` | `35503` | `35503` | `35503` | Continuous (`0.40.21`, 4 models) |
| `asrlab-openclaw-phase04.service` | `1972` | `1972` | `1972` | Continuous (`/readyz` `200`) |
| `asrlab-native-worker.service` | `689034` | `689034` | `689034` | Continuous |
| `asrlab-native-dashboard.service` | `689035` | `689035` | `689035` | Continuous (`19001` loopback auth `200`/`401`/`403`) |
| `asrlab-docker-rootless.service` | `1131` / `1460` | `1131` / `1460` | `1131` / `1460` | Continuous (`19` exited, `0` running, `0` ports) |
| `asrlab-endurance-24h.service` | `973098` / `973100` | `973098` / `973100` | `973098` / `973100` | Continuous (`RUNNING`) |
| `ssh.service` | `1027` | `1027` | `1027` | Continuous |
| `rustdesk.service` | `1014` / `406317` | `1014` / `406317` | `1014` / `406317` | Continuous |
| `NetworkManager.service` | `852` | `852` | `852` | Continuous |
| `netyetki-bot.service` | `1135` | `1135` | `1135` | Continuous *(see §9)* |

### Endurance V2 & Storage Snapshot (`2026-12-04T22:36:34Z`)
- **Run ID & Status:** `endurance-v2-20261204T1506Z` — **`RUNNING`** (`PID 973100`)
- **Progress:** `451` samples recorded (`27,041.7 s` / `7.51 h` elapsed), `451/451` (`100.0%`) 7-service availability
- **Workloads:** `2` completed, `0` failed, `4` pending, `0` cancelled, `0` policy-blocked, `0` orphaned containers, safety gate `ok: true` (`thermal_triggered: false`)
- **SQLite Integrity:** `state/orchestration.sqlite3` and `state/native_openclaw/orchestration.sqlite3` both returned `PRAGMA quick_check = [('ok',)]`
- **Root Filesystem (`/`):** `16,944,668,672 B` (**`15.78 GiB`** free / `97.87 GiB`; safely above `15.00 GiB` reserve and `15.25 GiB` dispatch floor)
- **Dedicated Data Partition (`/srv/asrlab-data`):** `542,837,092,352 B` (**`505.56 GiB`** free / `619.08 GiB`)

---

## 8. Historical Evidence Preservation

All historical records remain intact and unmodified:
- `archive/cloudflare_poc/README.md` (`2,438 B`) and complete PoC archive
- `reports/CLOUDFLARE_DECOMMISSIONING_2026-12-05.md` (`8,694 B`) and `reports/FINAL_POST_DECOMMISSIONING_AUDIT.md` (`35,489 B`)
- `/srv/asrlab-data/qwen4-evaluation/remote-gateway/audit.jsonl` (`2,043,205 B`, `0600`)
- `/srv/asrlab-data/qwen4-evaluation/endurance/endurance-v2-20261204T1506Z/INFRASTRUCTURE_CHANGES.json` (`3,372 B`, 4 entries)
- Systemd journals (`cloudflared.service`, `asrlab-remote-gateway.service`), Git history, and IEEE Access (`8,656,316 B`) / Turkish conference (`3,543,140 B`) publication packages

---

## 9. Separate Institutional Governance Finding (`netyetki-bot.service`)

- **Observed Operational State:** `netyetki-bot.service` (`PID 1135`, user systemd unit) remains `active (running)` and `enabled`. Neither its credentials nor its source files were accessed or modified.
- **Governance Separation:** Root-level host security checks confirm clean Cloudflare decommissioning, **not** institutional permission for automated campus portal authentication. Written authorization from university network administrators remains unverified in repository records and must be addressed separately from the Cloudflare decommissioning sign-off.

---

## 10. Remaining Verification Limitations

All host-level root blind spots from `FINAL_POST_DECOMMISSIONING_AUDIT.md` are now **resolved**. Only two non-root / off-host boundaries remain outside local CLI verification:
1. **Cloudflare Cloud Account State:** Account-side deletion of tunnel `asrlab-casper`, published route, Access application/policy, and DNS record was performed manually by the operator and corroborated externally by `studio.asrlab.cloud` NXDOMAIN (`getent` exit `2`), rather than queried via Cloudflare's API.
2. **Interactive Chrome DevTools Rendering:** As noted in `FINAL_POST_DECOMMISSIONING_AUDIT.md`, `chrome_devtools` MCP was not attached in this session; dashboard security and functionality were directly verified via authenticated/unauthenticated loopback HTTP checks, strict live `CSP: default-src 'self'`, byte-identical served assets, `45/45` tests, and the `00:58 TRT` Chrome 158 session on unchanged `PID 689035`.

---

## 11. Recommended Corrective Actions Requiring Operator Approval

No remediation was performed during this audit. Any action below requires explicit operator approval before execution:

1. **[Priority: High — Governance] Resolve institutional authorization for `netyetki-bot.service`:** Obtain written authorization from university network administrators, or coordinate disabling `netyetki-bot.service` in a maintenance window after Endurance V2 finishes (`2026-12-05 18:05 TRT`).
2. **[Priority: Medium — Host Hardening] Review host firewall (`ufw`) posture:** Because `ufw` is currently `inactive` with `ACCEPT` default policies while `sshd` (TCP `22`) and `rustdesk` (UDP `21119`/`39167`) listen on `0.0.0.0`, consider enabling `ufw` in a planned maintenance window **only after** pre-configuring explicit allow rules for authorized SSH and RustDesk sources so remote access is not locked out.
3. **[Priority: Low — Optional Hygiene] Clean up harmless inactive Cloudflare artifacts (if desired):**
   - `rm -f /home/matisse/ASRLab-AI-SDLC-Ubuntu/orchestrator/__pycache__/remote_gateway.cpython-310.pyc`
   - With `sudo`: `apt-get purge -y cloudflared`, `rm -f /var/cache/apt/archives/cloudflared_2026.12.0_amd64.deb`, and `rmdir /etc/cloudflared` (frees ~20 MB on `/` and clears dpkg's `rc` entry).
4. **[Priority: Low — Version Control] Commit rollback and audit reports locally:** Review `git status` and commit the local-only rollback changes and audit reports to local Git once approved.
