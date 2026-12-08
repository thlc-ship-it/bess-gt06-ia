# Como gerar o instalador do Windows (Instalar_BESS_GT06.exe)

O instalador leva junto um Python 3.13 portátil (embeddable oficial da python.org) com as bibliotecas do `requirements.txt`,
para rodar em qualquer Windows 64 bits sem Python e sem internet.

1. Monte a pasta `instalador/pacote/`:
   - `python/`: extraia `python-3.13.x-embed-amd64.zip` (python.org); no `python313._pth`, deixe as linhas
     `python313.zip`, `.`, `Lib\site-packages` e `import site`.
   - Bibliotecas: `py -3.13 -m pip install --only-binary=:all: --target pacote/python/Lib/site-packages -r requirements.txt`
     e depois `py -3.13 instalador/limpar.py pacote/python/Lib/site-packages` (tira testes e caches; evita caminhos longos).
   - `app/`: `git archive avaliacao-4 | tar -x -C pacote/app`.
   - `Abrir BESS GT-06.bat` (está nesta pasta) na raiz de `pacote/`.
   - `Artigo_GT06_BESS_IEEE.pdf` na raiz de `pacote/` (aberto pelo atalho e no fim da instalação).
2. Gere o ícone e as imagens do assistente: `py instalador/gerar_imagens.py` (Pillow; grava em `instalador/imagens/`).
3. Compile com o Inno Setup 6.7 ou mais novo: `ISCC.exe instalador/bess_gt06.iss`. Sai em `instalador/saida/Instalar_BESS_GT06.exe`.
