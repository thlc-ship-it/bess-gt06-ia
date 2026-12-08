# Como gerar o instalador do Windows (Instalar_BESS_GT06.exe)

O programa é o `app_desktop.py` (PySide6), empacotado pelo PyInstaller num executável de janela própria, 100% local:
não precisa de Python, navegador, servidor nem internet. Mesmo padrão do Simulador SEP.

Precisa de: Python 3.14 com `PySide6-Essentials`, `pyinstaller`, `matplotlib`, `pandas` e `Pillow`; Inno Setup 6.7 ou mais novo;
o artigo em `IA 2026.2/Projeto/Artigo/Artigo_GT06_BESS_IEEE.pdf`; e os dados já gerados (`data/processed/`, `docs/resultados/resultados.csv`).

Um comando, na raiz do projeto:

    powershell -ExecutionPolicy Bypass -File instalador\construir.ps1

Ele faz três passos:
1. `gerar_imagens.py`: ícone e imagens do assistente em `instalador/imagens/` (verde energia, amarelo solar, azul-noite).
2. PyInstaller: `BESS_GT06.exe` com os dados do estudo dentro, em `%LOCALAPPDATA%\BESS_GT06_build` (fora do OneDrive).
3. Inno Setup (`bess_gt06.iss`): `instalador/saida/Instalar_BESS_GT06.exe`, com tema claro/escuro, página de apresentação
   (`apresentacao.txt`), componentes (programa e artigo), atalho opcional na Área de Trabalho e opção de abrir no fim.

`-SemExecutavel` reaproveita o executável já gerado (só refaz imagens e instalador).
O AppId é fixo: o instalador novo atualiza a versão anterior no mesmo lugar e apaga os restos da versão 1 (Python portátil + Streamlit).
