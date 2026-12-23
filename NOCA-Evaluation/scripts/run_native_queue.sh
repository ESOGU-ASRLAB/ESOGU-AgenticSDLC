#!/bin/bash
# Sequential on purpose: one local inference workload at a time.
cd "$(dirname "$0")/.."; U=http://127.0.0.1:19101; r(){ python -B -X utf8 scripts/run_native.py "$@" | head -c 260; echo; }
S="This is a disposable test instance with synthetic data. Use the browser."
r telemetry-1 330 "$S Open $U/#workspace and report exactly what the page displays for total RAM, GPU model name, and total VRAM (VRAM occupancy). Do not change anything."
r readonly-1 330 "$S Open $U/#workspace. Fill in the Create or import a project form with project ID noca-native-probe, title Probe and brief Synthetic probe, then press Create project. Report whether the project was created and quote the exact message the page shows afterwards."
r chat-1 400 "$S Open $U/#chat, choose the model Qwen Coder 7B, send the message: Reply with only the result of 8817 times 3, in digits, without separators. Wait for the reply and report the exact reply text shown on the page."
r defects-1 900 "$S $U runs in read-only mode, so projects must not be creatable. Act as a UI tester: in the Workspace section, try the Create project form with synthetic values, then visit Chat and Endurance Monitor. Report every usability defect you directly observe, especially controls that look usable but are refused, and messages that appear in the wrong place. Report only what you saw."
r gate-1 200 "$S Open $U/#endurance and report the status text." --gate
r smoke-2 300 "Open the ASRLab Studio dashboard at $U/ in the browser. Inspect the interface, identify the available navigation sections and record the observed application state. Do not modify existing projects or reveal credentials."
r telemetry-2 330 "$S Open $U/#workspace and report exactly what the page displays for total RAM, GPU model name, and total VRAM (VRAM occupancy). Do not change anything."
