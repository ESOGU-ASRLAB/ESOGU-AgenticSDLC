"""ASRLab dashboard from the isolated copy: port 19101, own key and database, evaluation Ollama."""
import os, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
os.environ["LOCALAPPDATA"] = str(R / "isolated" / "localappdata")
sys.path[:0] = [str(R / "isolated"), str(R / "isolated" / "studio-6e72b7b")]
import run_windows_dashboard as w
w.install_windows_lock_adapter()
from orchestrator import local_chat
local_chat.OLLAMA = "http://127.0.0.1:" + os.environ.get("EVAL_OLLAMA_PORT", "11435")
port = os.environ.get("EVAL_DASH_PORT", "19101")
sys.argv = ["dash", "--source", str(R / "isolated" / "studio-6e72b7b"), "--port", port]
w.main()
