@echo off
cd /d "%~dp0"
echo ============================================
echo       AUTOASSEMBLY MES - ROSA & TURQUESA
echo ============================================
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo No se pudieron instalar las dependencias. Verifica tu conexion a Internet.
  pause
  exit /b 1
)
echo.
echo Iniciando AutoAssembly MES...
python app.py
pause
