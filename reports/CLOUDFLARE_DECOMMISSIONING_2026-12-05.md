# ASRLab Studio Cloudflare rollback

5 December 2026, Europe/Istanbul. The Cloudflare deployment demonstrated read-only access to ASRLab Studio. The host connector and application origin were decommissioned to restore local-only operation pending institutional authorization. The host passed final checks at 00:58 TRT.

## Service and listener checks

| Component | Before | After the application rollback |
| --- | --- | --- |
| Remote gateway user unit | Active, enabled, PID 1556793 | Stopped and disabled, then removed. systemd reports `not-found`, PID 0 |
| Remote origin | `127.0.0.1:19010` | No listener |
| Cloudflare connector | Active, enabled, PID 1365813 | Stopped and disabled, then removed. No process |
| Connector update units | Timer active and enabled, updater inactive and static | Timer disabled. Both unit files removed |
| Connector metrics | `127.0.0.1:20241` | No listener |
| Native Studio | `127.0.0.1:19001`, PID 689035 | Same PID and loopback-only listener. No dashboard restart required |
| Ollama | `127.0.0.1:11434`, PID 35503 | Same PID and listener. Version 0.40.21 |
| OpenClaw | `127.0.0.1:18789` and `[::1]:18789`, PID 1972 | Same PID and listeners. Readiness returned HTTP 200 |
| Native worker | Active, PID 689034 | Active, same PID |
| Rootless Docker | Active, unit PID 1131, daemon PID 1460 | Active, same unit PID |
| Endurance scheduler | Active, unit PID 973098, experiment PID 973100 | Active, same PIDs |
| Standalone Endurance Monitor unit | Inactive, disabled | Inactive and disabled. The unified dashboard serves the monitor |
| SSH | PID 1027, TCP 22 on IPv4 and IPv6 | Same PID and listeners |
| RustDesk | PID 1014, user listener on UDP 21119 | Same service PID and listener |
| NetworkManager | Active, PID 852 | Active, same PID |
| Institutional network authentication automation | `netyetki-bot.service` active and enabled, PID 1135 | Active and enabled, same PID |

The connector journal showed one application route to Studio on port 19010, a default HTTP 404 route, and disabled private-network routing. The host connector reported one active tunnel connection after the origin shutdown and before the connector shutdown. Eight teardown-related journal records followed the connector stop. The final host check found neither the connector process nor its metrics listener. The hostname failed to resolve from the workstation during the unauthenticated public check. Cloudflare account-side route and replica status remains for the authorized operator to verify.

## Local verification

- The protected Workspace and Endurance endpoints rejected missing or invalid keys with HTTP 401. The native dashboard rejected a public Host and a cross-site fetch with HTTP 403. An authenticated request to the retired remote-session endpoint returned HTTP 404.
- Authenticated Workspace listed 13 projects and eight Virtual Office actors. Chrome 158 verified local access-key login, project creation and prompt fields, four-model selectors, Human Approval and Autonomous modes, workflow inspection, Virtual Office, and Endurance Monitor. The verification observed zero external page requests and zero requests to the retired remote-session endpoint.
- The live dashboard served the revised JavaScript directly from disk while keeping the same PID. Layout, styles, artwork, and monitor assets were outside the frontend edit. No dashboard restart or deferred dashboard change is required.
- One existing release candidate opened through the artifact endpoint. Its 26,344-byte ZIP downloaded successfully and passed ZIP integrity verification with seven entries. Both existing SQLite stores were readable and retained their SQLite headers.
- The archived gateway, native platform, Endurance Monitor, and endurance scheduler suites passed all 45 tests on Python 3.10.12. Gateway tests used PyJWT 2.3.0 and cryptography 3.4.8. Live verification used read-only requests. Project mutations and SDLC execution were exercised with test fixtures. No additional inference workload was launched.
- The four installed tags returned by Ollama were `nemotron-3.5-lightning:30b-a3b-q4_K_M`, `qwen2.5-coder:7b`, `qwen2.5-coder:14b`, and `qwen4:35b-a3b-q4_K_M`.
- Endurance V2 `endurance-v2-20261204T1506Z` remained `RUNNING`. Samples advanced from 401 to 412. Two of six workloads had completed and four were pending. The safety gate was clear. The scheduled end remained 5 December 2026 at 18:05:52 TRT.
- The root filesystem had 16,980,066,304 bytes available before the rollback and 17,013,362,688 bytes (15.85 GiB) at the final measurement. Both measurements exceed the 15 GiB reserve.

## Evidence and changes

- Removed the installed remote gateway user unit and live `configs/remote_gateway.json`. Moved the implementation, security tests, reference unit, example settings, and third-party dependency list to the [inactive proof-of-concept archive](../archive/cloudflare_poc/README.md). The archived implementation, example settings, unit, and dependency list are byte-identical to the source in the pre-rollback Git revision. The archived tests differ only in their import path.
- Removed `cloudflared` 2026.12.0, its connector and updater unit files, its local tunnel token, and its dedicated APT source and signing key. Package metadata remains in dpkg's removed state with no conffiles. The removal transaction affected one package.
- Preserved the Git history, gateway audit log, system journal, sanitized screenshots, endurance records, and research publication files. The IEEE manuscript retains the HTTP 502 diagnosis. The private gateway audit log was 2,043,205 bytes at the final check. The two historical infrastructure records covering the deployment and the Fetch Metadata correction were retained. Appended gateway and connector rollback records bring `INFRASTRUCTURE_CHANGES.json` to four entries.
- Removed Cloudflare session detection from the actively served dashboard JavaScript. The served asset matched the repository file and its SHA-256 was `e9eca8d7c9c59381d28c5de7ab9685a71f4e5998233f58b076836974213a2504`.

| Operation | Result |
| --- | --- |
| `sudo -n systemctl disable --now cloudflared.service cloudflared-update.timer` | Exit 1. The host requires a sudo password |
| `systemctl --no-ask-password disable --now cloudflared.service cloudflared-update.timer` | Exit 1. The host requires interactive authorization |
| PolicyKit-authenticated `systemctl disable --now cloudflared.service cloudflared-update.timer` | Exit 0. Both units stopped and disabled |
| PolicyKit-authenticated `systemctl stop cloudflared-update.service`, `apt-get remove -y cloudflared`, removal of the six dedicated configuration files, and `systemctl daemon-reload` | Each operation exited 0 |
| `systemctl --user disable --now asrlab-remote-gateway.service` | Exit 0. The remote origin listener closed |
| Remove the matching installed gateway unit and `systemctl --user daemon-reload` | Exit 0 |
| Remove the ignored live gateway settings file | Exit 0 |
| `node --check dashboard/app.js` and `git diff --check` | Exit 0 |
| `python3 -B -m unittest archive.cloudflare_poc.tests.test_remote_gateway tests.test_endurance_monitor tests.test_native_endurance tests.test_native_platform` | Exit 0. 45 tests passed |
| Live browser verification and OpenClaw readiness check | Exit 0. An initial browser probe used the wrong form selector, and an initial probe of the OpenClaw root returned HTTP 404. Corrected probes passed |
| Public unauthenticated HTTPS check | curl exit 6. The hostname did not resolve from the workstation |
| Post-removal service and package verification | Exit 0 on the corrected check. Earlier probes expected an absent dpkg record and a PID field for the removed timer |
| Append the infrastructure changes | Exit 0 for both appends. Both original history entries were preserved |

## Remaining operator actions

- In the Cloudflare account, confirm the status of every connector for `asrlab-casper`, retire the Studio published route and DNS record, retire the dedicated Access application and policy after confirming their scope, and retire the tunnel and credential as appropriate. Keep the domain and retained audit evidence. [Cloudflare tunnel status](https://developers.cloudflare.com/tunnel/observability/) · [Tunnel and route management](https://developers.cloudflare.com/tunnel/features/locally-managed-tunnels/tunnel-useful-commands/)
- Confirm written institutional authorization for `netyetki-bot.service`, which automates campus portal authentication. If authorization is absent, disable it in a separate maintenance window with the institution’s network administrators and a continuity plan for authorized access.
