#!/usr/bin/env sh
# Lee Gmail (si está configurado) y abre el dashboard de postulaciones.
# Uso:  sh actualizar-dashboard.sh
cd "$(dirname "$0")" || exit 1
SCRIPT=".claude/skills/postulaciones/scripts/postulaciones.py"
PY=$(command -v python3 || command -v python)
echo "Actualizando postulaciones..."
if [ -f "datos/postulaciones/config/.env" ]; then
  "$PY" "$SCRIPT" sincronizar
else
  echo "No hay datos/postulaciones/config/.env: se omite la lectura de Gmail."
fi
"$PY" "$SCRIPT" dashboard --abrir
