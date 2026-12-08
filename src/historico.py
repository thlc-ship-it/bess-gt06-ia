"""Histórico por avaliação: congela uma versão e gera o índice navegável (index.html).

Uso:
    python -m src.historico            # (re)gera o índice em IA 2026.2/Historico_por_Avaliacao/index.html
    python -m src.historico congelar 1 # congela a avaliação 1 (precisa da tag git avaliacao-1)

Congelar = copiar a pasta Apresentacao_Na_Avaliacao, salvar o código exato da tag em .zip e registrar o commit.
Antes de congelar a avaliação N:  git add -A && git commit -m "..." && git tag -a avaliacao-N -m "..."
"""
import html
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
GERAL = RAIZ.parent.parent                      # .../IA 2026.2
BASE = GERAL / "Historico_por_Avaliacao"

AVALIACOES = {
    1: ("13/10/2026", "Preparação e tratamento dos dados",
        ["Base de dados inicial organizada e documentada", "Escopo, requisitos e metodologia (apresentação adiada de 06/10 para 13/10)"]),
    2: ("27/10/2026", "Cancelada pelo professor: o conteúdo passou para a 4ª Avaliação",
        ["Simulador técnico e modelo econômico (agora na 4ª Avaliação)"]),
    3: ("17/11/2026", "Cancelada pelo professor: o conteúdo passou para a 4ª Avaliação",
        ["Modelo técnico e econômico de um único consumidor", "Operação da bateria: regra simples e aprendizado por reforço (escopo enxuto, a confirmar)", "Primeiros resultados do caso"]),
    4: ("08/12/2026", "Entrega final (junta 2ª, 3ª e 4ª): caso único, Q-learning, software e artigo",
        ["Software e código-fonte", "Documentação", "Artigo no formato IEEE Access (10 a 20 páginas)", "Apresentação e defesa"]),
}


def pasta_da(n):
    data = AVALIACOES[n][0].replace("/", "-")
    return BASE / f"{n}a_Avaliacao_{data}"


def _git(*args):
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def congelar(n):
    tag = f"avaliacao-{n}"
    try:
        commit = _git("rev-parse", "--short", f"{tag}^{{commit}}")  # tag anotada: o hash do commit, e não o da tag
    except SystemExit:
        raise SystemExit(f"A tag {tag} não existe. Faça: git add -A && git commit -m \"...\" && git tag -a {tag} -m \"...\"")
    msg = _git("log", "-1", "--format=%s", tag)
    data_commit = _git("log", "-1", "--format=%cd", "--date=format:%d/%m/%Y %H:%M", tag)
    destino = pasta_da(n)
    destino.mkdir(parents=True, exist_ok=True)
    origem = GERAL / f"Apresentacao_{n}a_Avaliacao"
    if origem.exists():
        if (destino / "Apresentacao").exists():
            try:
                shutil.rmtree(destino / "Apresentacao")     # a versão congelada substitui a anterior por inteiro
            except PermissionError:                         # pastas do OneDrive: o rmdir do cmd costuma funcionar
                subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", str(destino / "Apresentacao")], check=False)
        shutil.copytree(origem, destino / "Apresentacao")
    zip_codigo = destino / f"codigo_{tag}.zip"
    _git("archive", "--format=zip", "-o", str(zip_codigo), tag)
    data, titulo, entregas = AVALIACOES[n]
    (destino / "ENTREGUE.md").write_text(
        f"# {n}ª Avaliação ({data}): {titulo}\n\n"
        f"- Versão congelada em: {datetime.now():%d/%m/%Y %H:%M}\n"
        f"- Tag do Git: `{tag}` (commit `{commit}`, de {data_commit})\n"
        f"- Mensagem do commit: {msg}\n\n"
        "## O que esta pasta guarda\n\n"
        "- `Apresentacao/`: o pacote apresentado (`PARA_O_PROFESSOR/`: relatório, slides, gráficos, base de dados e código; `SO_PARA_O_GRUPO/`: roteiro, falas e pendências).\n"
        f"- `codigo_{tag}.zip`: o código exato desta versão (arquivos versionados na tag `{tag}`).\n\n"
        "## Entregas desta avaliação\n\n" + "\n".join(f"- {e}" for e in entregas) + "\n\n"
        f"Para voltar a esta versão do código: `git checkout {tag}`.\n", encoding="utf-8")
    print(f"avaliação {n} congelada em {destino}")
    gerar_indice()


def _link(caminho, texto):
    return f'<a href="{quote(caminho.as_posix())}">{html.escape(texto)}</a>'


def gerar_indice():
    BASE.mkdir(parents=True, exist_ok=True)
    hoje = datetime.now().date()
    cartoes = []
    for n, (data, titulo, entregas) in AVALIACOES.items():
        pasta = pasta_da(n)
        congelada = (pasta / "ENTREGUE.md").exists()
        d = datetime.strptime(data, "%d/%m/%Y").date()
        if "Cancelada" in titulo:
            status, cor = "Cancelada", "#A0AEC0"
        elif congelada:
            status, cor = "Entregue e congelada", "#2F855A"
        elif d <= hoje:
            status, cor = "Hoje: congelar após apresentar" if d == hoje else "Pendente de congelar", "#DD6B20"
        else:
            status, cor = "Planejada", "#718096"
        links = ""
        if congelada:
            rel = pasta.relative_to(BASE)
            itens = []
            for sub, rotulo in [("Apresentacao/PARA_O_PROFESSOR/01_Relatorio_Base_de_Dados.pdf", "Relatório da base de dados"),
                                ("Apresentacao/PARA_O_PROFESSOR/02_Slides/Apresentacao_1a_Avaliacao.pptx", "Slides (PowerPoint)"),
                                ("Apresentacao/PARA_O_PROFESSOR/04_Base_de_Dados/pendencias_2a_avaliacao.md", "Pendências para a 2ª Avaliação"),
                                ("Apresentacao/PARA_O_PROFESSOR/04_Base_de_Dados", "Base de dados"), ("Apresentacao/PARA_O_PROFESSOR/03_Graficos", "Gráficos"),
                                (f"codigo_avaliacao-{n}.zip", "Código desta versão (zip)"), ("ENTREGUE.md", "Registro da versão")]:
                if (pasta / sub).exists():
                    itens.append("<li>" + _link(rel / sub, rotulo) + "</li>")
            links = "<ul class='links'>" + "".join(itens) + "</ul>"
        cartoes.append(
            f"<section class='card'><div class='topo'><h2>{n}ª Avaliação</h2><span class='status' style='background:{cor}'>{status}</span></div>"
            f"<p class='sub'>{html.escape(titulo)} · <b>{data}</b></p><p class='rot'>Entregas previstas</p>"
            "<ul>" + "".join(f"<li>{html.escape(e)}</li>" for e in entregas) + f"</ul>{links}</section>")
    pagina = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Histórico por avaliação · BESS + MMGD</title>
<style>
:root{{--bg:#f7fafc;--fg:#1a202c;--card:#fff;--mut:#4a5568;--bd:#e2e8f0;--navy:#12263f}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f1720;--fg:#e2e8f0;--card:#18222e;--mut:#a0aec0;--bd:#2d3a4a}}}}
body{{margin:0;font-family:Segoe UI,Calibri,Arial,sans-serif;background:var(--bg);color:var(--fg)}}
header{{background:var(--navy);color:#fff;padding:28px 6vw}}header h1{{margin:0 0 6px;font-size:1.7rem}}header p{{margin:0;color:#cbd5e0}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px;padding:24px 6vw}}
.card{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:18px 20px}}
.topo{{display:flex;justify-content:space-between;align-items:center;gap:8px}}.card h2{{margin:0;font-size:1.25rem}}
.status{{color:#fff;font-size:.78rem;padding:3px 10px;border-radius:999px;white-space:nowrap}}
.sub{{color:var(--mut);margin:8px 0}}.rot{{font-weight:600;margin:12px 0 4px}}ul{{margin:4px 0 0;padding-left:20px}}li{{margin:3px 0}}
.links{{margin-top:12px;padding-top:10px;border-top:1px solid var(--bd)}}a{{color:#2b6cb0;text-decoration:none}}a:hover{{text-decoration:underline}}
footer{{padding:8px 6vw 28px;color:var(--mut);font-size:.85rem}}
</style></head><body>
<header><h1>Análise técnico-econômica de BESS em consumidor com MMGD</h1><p>Histórico por avaliação · IA 2026.2 · Prof. Sodré · Tarcízio, Julya, Vinícius e Victor</p></header>
<main>{''.join(cartoes)}</main>
<footer>Índice gerado por <code>python -m src.historico</code> em {datetime.now():%d/%m/%Y %H:%M}. Para congelar uma avaliação: crie a tag no Git e rode <code>python -m src.historico congelar N</code>.</footer>
</body></html>"""
    (BASE / "index.html").write_text(pagina, encoding="utf-8")
    (BASE / "LEIA-ME.md").write_text(
        "# Histórico por avaliação\n\nAbra `index.html` no navegador para ver as quatro avaliações, o status de cada uma e os links para o que foi entregue.\n\n"
        "## Como guardar uma avaliação (repetir a cada entrega)\n\n"
        "1. No repositório (`Projeto/bess-mmgd`): `python -m pytest -q` e `python -m src.base` (devem passar).\n"
        "2. `git add -A` e `git commit -m \"N ª Avaliação: ...\"`, depois `git tag -a avaliacao-N -m \"N ª Avaliação\"`.\n"
        "3. Monte a pasta `IA 2026.2/Apresentacao_Na_Avaliacao` (relatório, slides, gráficos, base de dados).\n"
        "4. `python -m src.historico congelar N`: copia a apresentação, guarda o código exato da tag em .zip e atualiza o índice.\n\n"
        "Cada pasta congelada fica intacta; o trabalho continua no repositório, e a tag permite voltar a qualquer versão (`git checkout avaliacao-N`).\n\n"
        "A pasta `0_Arquivo_escopo_amplo_ate_03-11-2026` guarda tudo o que foi feito antes do recomeço com escopo enxuto "
        "(código, apresentação, entregas originais e planejamento; tag `escopo-amplo-final`).\n",
        encoding="utf-8")
    print("índice:", BASE / "index.html")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "congelar":
        congelar(int(sys.argv[2]))
    else:
        gerar_indice()
