"""Isolated read-only dashboard. usage: run_trial_dashboard.py <source-dir> <state-dir> <port>"""
import os, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; src, state, port = sys.argv[1:4]
Path(state).mkdir(parents=True, exist_ok=True); os.environ["LOCALAPPDATA"] = state
sys.path[:0] = [str(R / "isolated"), src]
import run_windows_dashboard as w
w.install_windows_lock_adapter()
from orchestrator import local_chat
local_chat.OLLAMA = "http://127.0.0.1:11435"
sys.argv = ["dash", "--source", src, "--port", port]; w.main()
