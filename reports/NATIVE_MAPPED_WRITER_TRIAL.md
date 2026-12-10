# Native mapped-writer trial

The scoped ownership configuration passed deterministic verification. The full Developer task failed independent behavioral acceptance. BKANBER authorized a single disposable edit session, and both native editing turns reused that session. The edit profile used container UID/GID 0:0, which the rootless kernel mapping translated to ordinary host UID/GID 1000:1000. All test execution used container UID/GID 1000:1000. [Authorization](../state/native_openclaw/duration-mapped-01/AUTHORIZATION.json) · [Deterministic fixture](../state/native_openclaw/duration-mapped-01/DETERMINISTIC_PASS.json)

| Check | Outcome |
| --- | --- |
| Deterministic creation, atomic edit and host read | Passed. Both new files retained mode 0600 and the expected SHA-256 |
| Sandbox isolation | Passed. Rootless, network disabled, read-only root, capabilities dropped, no-new-privileges, seccomp and resource limits checked |
| Native read and write | OpenClaw confirmed both tools. Nemotron created a host-readable source file |
| Native sandbox exec and genuine failure | Native nonroot exec ran the trusted fixture and found two out-of-day input failures |
| Native source repair | OpenClaw confirmed the edit. Nemotron added an upper-bound check |
| Independent post-repair test | Failed. The upper-bound case passed and a negative starting minute still failed to raise `ValueError` |

[Write receipt](../state/native_openclaw/duration-mapped-01/evidence/01-create/response.json) · [Native source failure](../state/native_openclaw/duration-mapped-01/evidence/02-observe-retry/native-test-failure.json) · [Repair receipt](../state/native_openclaw/duration-mapped-01/evidence/03-repair/response.json) · [Independent test](../state/native_openclaw/duration-mapped-01/evidence/INDEPENDENT.log)

Two controller-side issues were preserved in the trial history. The model's first native copy dropped the final newline despite claiming exact byte equality. Review proved that this was the only byte difference and that the Python AST was unchanged. The stricter copy guard's failed record remains, and the behavioral work used the exact reviewed model-written bytes. The first test turn timed out while trying to read a fixture directory whose controller umask blocked the subordinate UID. After confirming that turn had ended, I granted only the test UID read and traversal access on that directory and retried once. The sandbox mount stayed read-only. An earlier deterministic launch failed its identity check because the Docker user argument had been passed incorrectly. I corrected the fixture runner and reran it before any model turn. [Creation review](../state/native_openclaw/duration-mapped-01/evidence/01-create/REVIEWED_CREATION.json) · [Test mount reconciliation](../state/native_openclaw/duration-mapped-01/evidence/02-observe/TEST_MOUNT_RECONCILIATION.json)

Nemotron authored the original application source and the repair. Codex authored the harness and acceptance fixture. The trial used four native turns, including the test-mount retry, and one source repair. The failed behavioral gate prevented the eight-role SDLC run. The three session containers were stopped and retained. Ollama had zero resident models afterward, and 15.61 GiB remained free. Gateway and remote services, model inventory and historical workflow records were left in place. [Acceptance receipt](../state/native_openclaw/duration-mapped-01/evidence/ACCEPTANCE.json) · [Shutdown and isolation evidence](../state/native_openclaw/duration-mapped-01/evidence/SHUTDOWN.json)
