@echo off
rem Instala (so na 1a vez) e abre a ferramenta no navegador. Windows. Precisa de Python 3.11 a 3.14 e internet na 1a vez.
chcp 65001 >nul
cd /d "%~dp0"
set "VPY=.venv\Scripts\python.exe"
if exist ".venv\instalado.ok" goto abrir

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
echo ok> ".venv\instalado.ok"

:abrir
echo.
echo Abrindo a ferramenta em http://localhost:8501
echo Deixe esta janela aberta enquanto usa. Para sair, feche esta janela.
start "" cmd /c "timeout /t 8 >nul & start http://localhost:8501"
"%VPY%" -m streamlit run app.py --server.port 8501
pause
exit /b 0

:erro
echo.
echo A instalacao falhou. Confira a internet e rode este arquivo de novo.
pause
exit /b 1
