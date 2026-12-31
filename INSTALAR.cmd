@echo off
chcp 65001 >nul
title Instalar el kit de videos
cd /d "%~dp0"
python -c "import sys; sys.exit(sys.version_info[:2] < (3,11))" >nul 2>nul
if errorlevel 1 (
  echo Falta Python. Lo instalo con winget...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo.
  echo Listo. CIERRE esta ventana y vuelva a abrir INSTALAR.cmd
  pause
  exit /b
)
python -X utf8 instalar.py --programas --conectores %*
echo.
pause
