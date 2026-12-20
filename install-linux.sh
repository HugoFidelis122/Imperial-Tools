#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

if [ "${1:-}" = "--builder" ]; then
  pip install -r requirements-builder.txt
fi

if ! python -c "import tkinter" >/dev/null 2>&1; then
  echo "Aviso: Tkinter não encontrado. Instale o pacote do sistema (ex.: sudo apt install python3-tk)."
fi

python -m imperial.main
