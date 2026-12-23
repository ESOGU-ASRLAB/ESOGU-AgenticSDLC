# What was masked

This bundle is a masked copy. The originals are unchanged on the evaluation machine.

| Item | Replacements |
|---|---|
| user name | 1054 |
| host name | 0 |
| operator name | 2 |
| email | 0 |
| GPU id | 0 |
| private or campus IP | 0 |

19 files were changed by masking, so their checksums differ from the originals:

- `evidence/baseline/agenticsdlc__ported__native.log`
- `evidence/baseline/agenticsdlc__ported__shim.log`
- `evidence/baseline/agenticsdlc__tests.test_endurance_monitor__native.log`
- `evidence/baseline/agenticsdlc__tests.test_endurance_monitor__shim.log`
- `evidence/baseline/agenticsdlc__tests.test_native_endurance__native.log`
- `evidence/baseline/agenticsdlc__tests.test_native_endurance__shim.log`
- `evidence/baseline/agenticsdlc__tests.test_native_platform__native.log`
- `evidence/baseline/agenticsdlc__tests.test_native_platform__shim.log`
- `evidence/baseline/studio-6e72b7b__ported__native.log`
- `evidence/baseline/studio-6e72b7b__ported__shim.log`
- `evidence/baseline/studio-6e72b7b__tests.test_endurance_monitor__native.log`
- `evidence/baseline/studio-6e72b7b__tests.test_endurance_monitor__shim.log`
- `evidence/baseline/studio-6e72b7b__tests.test_native_endurance__native.log`
- `evidence/baseline/studio-6e72b7b__tests.test_native_endurance__shim.log`
- `evidence/baseline/studio-6e72b7b__tests.test_native_platform__native.log`
- `evidence/baseline/studio-6e72b7b__tests.test_native_platform__shim.log`
- `evidence/baseline/summary.json`
- `evidence/eval-ollama.err.log`
- `windows-trials/eval-ollama.err.log`

Screenshots: 32 of 32 passed the credential check (`evidence/screenshot_check.json`).

Loopback addresses such as `127.0.0.1:19001` and container-only names were kept. They are needed to follow the tests and cannot be reached from another machine.
