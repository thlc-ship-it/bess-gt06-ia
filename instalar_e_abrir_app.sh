#!/usr/bin/env bash
# Instala (só na 1ª vez) e abre a ferramenta no navegador. macOS e Linux. Precisa de Python 3.11 a 3.14 e internet na 1ª vez.
# Uso: bash instalar_e_abrir_app.sh
set -e
cd "$(dirname "$0")"
if [ ! -f .venv/instalado.ok ]; then
  PY=""
  for c in python3.12 python3.13 python3.11 python3.14 python3; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c "import sys; raise SystemExit(0 if (3,11) <= sys.version_info[:2] <= (3,14) else 1)"; then PY="$c"; break; fi
  done
  if [ -z "$PY" ]; then echo "Instale o Python 3.12 (https://www.python.org/downloads/) e rode de novo."; exit 1; fi
  echo "Usando $PY. Instalando as bibliotecas (alguns minutos, precisa de internet)..."
  rm -rf .venv
  "$PY" -m venv .venv
  .venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt
  echo ok > .venv/instalado.ok
fi
echo "Abrindo http://localhost:8501 (Ctrl+C para sair)"
( sleep 8; (xdg-open http://localhost:8501 || open http://localhost:8501) >/dev/null 2>&1 ) &
.venv/bin/python -m streamlit run app.py --server.port 8501
