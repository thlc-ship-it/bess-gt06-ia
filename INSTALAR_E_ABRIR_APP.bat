@echo off
rem Instala (so na 1a vez) e abre o programa (janela propria, 100% local). Windows. Precisa de Python 3.11 a 3.14 e internet na 1a vez.
chcp 65001 >nul
cd /d "%~dp0"
set "VPY=.venv\Scripts\python.exe"
if exist ".venv\instalado_v2.ok" goto abrir

echo [1/3] Procurando Python 3.11 a 3.14...
set "PY="
for %%v in (3.12 3.13 3.11 3.14) do (
  if not defined PY ( py -%%v -c "import sys" >nul 2>&1 && set "PY=py -%%v" )
)
if not defined PY (
  python -c "import sys; raise SystemExit(0 if (3,11) <= sys.version_info[:2] <= (3,14) else 1)" >nul 2>&1 && set "PY=python"
)
if not defined PY (
  echo.
  echo Nao achei Python 3.11 a 3.14 neste computador.
  echo Instale o Python 3.12 em https://www.python.org/downloads/
  echo marcando "Add python.exe to PATH", e rode este arquivo de novo.
  pause
  exit /b 1
)
echo Usando: %PY%

echo [2/3] Criando o ambiente do programa (pasta .venv)...
if exist .venv rmdir /s /q .venv
%PY% -m venv .venv || goto erro

echo [3/3] Instalando as bibliotecas (alguns minutos, precisa de internet)...
"%VPY%" -m pip install --disable-pip-version-check -q -r requirements.txt || goto erro
echo ok> ".venv\instalado_v2.ok"

:abrir
echo.
echo Abrindo o BESS GT-06...
start "" "%~dp0.venv\Scripts\pythonw.exe" app_desktop.py
exit /b 0

:erro
echo.
echo A instalacao falhou. Confira a internet e rode este arquivo de novo.
pause
exit /b 1
