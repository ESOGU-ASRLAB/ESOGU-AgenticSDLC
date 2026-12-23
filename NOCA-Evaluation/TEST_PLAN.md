# Test plan

## Approaches compared

| ID | Approach | Who decides the next action |
|---|---|---|
| A | Deterministic checks over HTTP, plus ASRLab's own unit tests | fixed script |
| B | NOCA native agent with a local model | NOCA planner and executor (Qwen4 35B) |
| C | NOCA controllers driven directly | fixed script written by Claude |

C uses the same signed controllers and routes as NOCA Lite. One real `noca-agent` Lite session was also run to prove that path. The request asked for Codex to drive Lite; this work was done by Claude, so C must not be read as a Codex result.

## Rules

- Verdicts come from outside the agent: `nvidia-smi`, Windows memory counters, the dashboard database, HTTP status codes and a fixed arithmetic answer. NOCA's own "succeeded" is recorded but never decides PASS.
- Only the agent's final answer is scored, never the question or plan.
- Anything that could change data runs on the isolated dashboard. On the live dashboard, only read requests and requests that must be refused were sent.
- One local model workload at a time.
- PASS, FAIL, BLOCKED and NOT RUN are used literally. Partial coverage is stated in the notes.

## Scenarios

| ID | Scenario | Ground truth |
|---|---|---|
| T01 | Startup | launcher exit code, process IDs, HTTP readiness |
| T02 | Chat | 8817 × 3 = 26451 |
| T03 | Model list | Ollama `/api/tags` |
| T04 | Workspace navigation | URL fragment and eight role names |
| T05 | Endurance Monitor | API reports zero runs; page must say so |
| T06 | Telemetry | `nvidia-smi`, Windows memory counters |
| T07 | Read-only policy | HTTP 405 and unchanged database rows |
| T08 | Connectivity | HTTP 200 and loopback-only listeners |
| T09 | Error handling | Ollama pointed at a dead port |
| T10 | Offline operation | chat while name resolution was down |
| T11–T26 | Full SDLC | BLOCKED: needs the Ubuntu worker |

Two extra checks, T07-UX1 and T07-UX2, were added after NOCA's first run exposed defects, to measure whether they reproduce.
