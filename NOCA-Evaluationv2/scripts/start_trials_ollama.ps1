# Second, loopback-only Ollama for NOCA: same model store, 64K context, never prunes blobs.
$root = Split-Path -Parent $PSScriptRoot
$env:OLLAMA_HOST='127.0.0.1:11435'; $env:OLLAMA_NO_CLOUD='1'; $env:OLLAMA_NUM_PARALLEL='1'
$env:OLLAMA_MAX_LOADED_MODELS='1'; $env:OLLAMA_CONTEXT_LENGTH='65536'; $env:OLLAMA_NOPRUNE='1'
$env:OLLAMA_MODELS="$env:USERPROFILE\.ollama\models"; $env:OLLAMA_KEEP_ALIVE='10m'
$p = Start-Process -FilePath (Join-Path (Split-Path -Parent $root) 'ASRLab-Windows\ollama-0.40.21\ollama.exe') -ArgumentList serve -WindowStyle Hidden -PassThru -RedirectStandardOutput "$root\windows-trials\eval-ollama.out.log" -RedirectStandardError "$root\windows-trials\eval-ollama.err.log"
$p.Id | Set-Content "$root\windows-trials\eval-ollama.pid" -Encoding ascii
"eval ollama pid $($p.Id)"
