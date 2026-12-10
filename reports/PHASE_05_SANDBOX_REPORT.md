# Phase 05 sandbox acceptance

Rootless Docker 29.10.1 passed the live isolation and calculator acceptance checks on 2 December 2026. The authorized disposable container ran as UID/GID 0 inside its user namespace. Kernel maps for both IDs mapped that identity to the ordinary Ubuntu UID/GID 1000. Before running the model, a deterministic fixture verified mode-0600 ownership, creation, reading and replacement across the host and container boundary.

The OpenClaw-created container had a read-only root filesystem, no network, all capabilities dropped, no elevated privileges, seccomp, no port or device passthrough and a narrow workspace mount with empty managed skills mounts. The tests checked isolation with dummy files and verified kernel limits of two CPUs, 1 GiB RAM, zero container swap and 256 PIDs. The private image ID and full checks are in the [review receipt](../logs/phase-05-reviewed-tests.json).

The calculator and its tests were generated in separate fresh sessions at 16,384 tokens. Each used exactly one successful write tool call. The files were reviewed and SHA-256 checked before execution. Six independent tests and seven model-generated tests passed with exit code 0 inside the disposable sandbox. [Generation and resource measurements](COMBINED_RESOURCE_BENCHMARK.json)

Peak GPU use was 6,820 MiB and peak sandbox RAM was 5.844 MiB. Host swap-out increased by 26,827 pages during sampling. The prior 16,384-token combined context probe passed. The 32,768-token combined probe was held at its memory preflight, so the combined runtime remains at 16,384 tokens. [Context probe](../logs/phase-05-contexts.log)

The WD Elements archive volume passed the scoped 64 MiB benchmark at 110.58 MB/s sequential write with fsync and 130.59 MB/s direct read. About 29.9 GiB of internal disk was available during acceptance. The backup dry run and three storage tests passed. [Storage measurements](STORAGE_BENCHMARK.json) · [Infrastructure checks](../logs/phase-05-infrastructure-check.log)
