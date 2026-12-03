#!/usr/bin/env bash
# Lanceur Linux / macOS de Jumping Jack (équivalent de Lancer.bat).
cd "$(dirname "$0")" || exit 1
if [ -x ".venv/bin/python" ]; then
    PYTHON=".venv/bin/python"
else
    PYTHON="python3"
fi
exec "$PYTHON" -m jumpingjack "$@"
