@echo off
rem Abre a ferramenta do GT-06 no navegador usando o Python que vem junto (nao precisa instalar nada).
chcp 65001 >nul
title BESS GT-06 - deixe esta janela aberta enquanto usa
cd /d "%~dp0app"
echo Abrindo a ferramenta em http://localhost:8501 ...
echo Deixe esta janela aberta enquanto usa. Para sair, feche esta janela.
start "" cmd /c "timeout /t 6 >nul & start http://localhost:8501"
"%~dp0python\python.exe" -m streamlit run app.py --server.port 8501
pause
