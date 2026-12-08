#!/bin/sh
# docker compose nativo (Linux, macOS) ou o do WSL (Windows).
if command -v docker >/dev/null 2>&1; then
    exec docker compose "$@"
elif command -v wsl >/dev/null 2>&1; then
    exec wsl docker compose "$@"
fi
echo "Docker não encontrado: instale o Docker ou o Docker no WSL." >&2
exit 127
