# NOCA compatibility report

NOCA v0.0.2-dev-v1 on Windows 11 with local Ollama models.

## Can NOCA run here?

| Part | Works here? | Evidence |
|---|---|---|
| Native agent, fully local | Yes, as a standalone container | `evidence/native/` |
| Lite mode | Yes | `evidence/lite_smoke_status.json`: 5 requests, 0 errors |
| Browser, computer and terminal controllers | Yes, all three ready in a Linux container | `evidence/desktop_probe.txt` |
| NOCA CLI, OpenShell gateway, model router | Not tested | Needs Ubuntu on WSL2 |
| Controlling the Windows desktop itself | Not tested | A signed Windows controller package exists. It would act on the operator's live desktop. |
| Agent-local shell (`task_command`) | No, by NOCA's stated requirement | Needs Landlock ABI 3. Docker Desktop's kernel 5.15 reports ABI 1. Target control is unaffected. |

## Which local models work?

NOCA needs real tool calls. Screenshot tasks also need image input. Each installed candidate was tested through Ollama's OpenAI-compatible endpoint.

| Model | Forced tool call | Screenshot input | Suitable |
|---|---|---|---|
| `qwen4:35b-a3b-q4_K_M` | Correct | Correct, read the title "ASRLab Studio" in 10 s | **Yes** |
| `nemotron-3.5-lightning:30b-a3b-q4_K_M` | Correct | Rejected: HTTP 400, no multimodal support | No screenshots |
| `qwen2.5-coder:14b` | Wrote the call as plain text | Rejected: HTTP 400 | No |

Nemotron 3.5 Lightning is not the Nemotron that NOCA has settings for; that one is Nemotron 3.5 Super VL. It might serve as a text-only planner beside a vision model, but on this GPU the two would have to swap in and out of memory. That was not tested.

## Settings that mattered

- **Context length.** ASRLab's Ollama is fixed at 16,384 tokens. NOCA's own estimate passed 19,000 input tokens in the first task, so a second Ollama with 65,536 was used. The ASRLab setting was not changed.
- **Model name.** NOCA selects its Qwen4 settings by model name, and Ollama's tag does not match. `profile_model = "local:qwen/qwen4-35b-a3b"` fixes that.
- **Host name.** Ollama answers 403 to unknown host names. A name ending in `.internal` is accepted.
- **Memory.** Qwen4 uses about 34 GiB at this context, of which 15–16 GiB fits on the GPU. The rest runs from system RAM.

## Release choice

| Release | Type | Open-weight model support | Used |
|---|---|---|---|
| v0.0.1 | stable | none in the agent source | signatures verified only |
| v0.0.2-dev-v1 | pre-release, 22 December 2026 | Qwen4, Nemotron VL, Gemma and others | yes |

Both releases have valid NVIDIA signatures on their Linux controllers and agent image. NVIDIA's Cosign check skips the public transparency log, so it proves who signed the image but not when.

## Approvals and audit

NOCA pauses before actions that could change the target unless `--approve-tools` is given. Every model request, tool call and result is stored in a local SQLite log with screenshots. Known secrets are filtered, but page text and screenshots are not, so the state folder should be treated as sensitive.
