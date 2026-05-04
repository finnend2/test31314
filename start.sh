#!/usr/bin/env bash
set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  RAP MARKET CL — Setup & Launch"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 1. Python & pip
python3 -m pip install --upgrade pip --quiet

# 2. Dependencias
pip install flask cryptography python-dotenv gunicorn --quiet

# 3. Crear carpeta de templates si no existe
mkdir -p templates

# 4. Lanzar con Gunicorn (producción)
echo ""
echo "✅ Dependencias instaladas."
echo "🚀 Iniciando en http://0.0.0.0:5000 ..."
echo ""

gunicorn app:app \
  --bind 0.0.0.0:5000 \
  --workers 2 \
  --timeout 60 \
  --log-level info
