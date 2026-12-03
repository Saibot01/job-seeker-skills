@echo off
rem Lee Gmail (si está configurado) y abre el dashboard de postulaciones. Doble clic para usarlo.
chcp 65001 >nul
cd /d "%~dp0"
set "SCRIPT=.claude\skills\postulaciones\scripts\postulaciones.py"
echo Actualizando postulaciones...
echo.
if exist "datos\postulaciones\config\.env" (
  python "%SCRIPT%" sincronizar
) else (
  echo No hay datos\postulaciones\config\.env: se omite la lectura de Gmail.
)
echo.
python "%SCRIPT%" dashboard --abrir
echo.
pause
