#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
exe="$(command -v codex || true)"
if [[ -z "$exe" ]]; then
  # Resolve the currently installed official Windows app package. No credential reads.
  if command -v powershell.exe >/dev/null; then
    win="$(powershell.exe -NoProfile -Command '$p=Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1; if($p){Join-Path $p.InstallLocation "app\\resources\\codex.exe"}' | tr -d '\r' | tail -n 1)"
    if [[ -n "$win" ]]; then exe="$(wslpath -u "$win" 2>/dev/null || true)"; fi
  fi
fi
if [[ -n "$exe" && -x "$exe" ]]; then
  exec python3 run.py --codex-exe "$exe" "$@"
fi
echo "Codex nao localizado; painel disponivel com dados existentes."
exec python3 run.py "$@"
