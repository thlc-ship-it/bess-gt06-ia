"""Gera o ícone (bess_gt06.ico) e as imagens do assistente do instalador (Pillow).
Uso: py -3.14 instalador/gerar_imagens.py   (grava em instalador/imagens/)
Paleta: verde energia #059669/#10B981, amarelo solar #FBBF24, fundo azul-noite #0F172A.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).parent / "imagens"
NOITE, NOITE2 = (15, 23, 42), (30, 58, 95)
VERDE, VERDE2 = (5, 150, 105), (16, 185, 129)
SOL, SOL2 = (251, 191, 36), (253, 224, 71)
BRANCO = (248, 250, 252)
FONTE = "C:/Windows/Fonts/segoeuib.ttf"
FONTE_N = "C:/Windows/Fonts/segoeui.ttf"


def degrade(w, h, c1, c2):
    """Degradê diagonal c1 (topo-esquerda) -> c2 (base-direita)."""
    g = Image.new("RGB", (w, h))
    px = g.load()
    for y in range(h):
        for x in range(w):
            t = (x / w + y / h) / 2
            px[x, y] = tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))
    return g


def desenhar_simbolo(d, cx, cy, s, fundo):
    """Sol atrás de uma bateria com raio. s = lado de referência em px."""
    # sol com raios
    sx, sy, r = cx + 0.16 * s, cy - 0.17 * s, 0.15 * s
    for i in range(12):
        import math
        a = i * math.pi / 6
        x1, y1 = sx + math.cos(a) * r * 1.28, sy + math.sin(a) * r * 1.28
        x2, y2 = sx + math.cos(a) * r * 1.62, sy + math.sin(a) * r * 1.62
        d.line([(x1, y1), (x2, y2)], fill=SOL, width=max(2, round(0.035 * s)))
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=SOL)
    d.ellipse([sx - r * 0.62, sy - r * 0.75, sx + r * 0.25, sy - r * 0.05], fill=SOL2)
    # bateria (contorno com espaço do fundo para destacar do sol)
    bw, bh = 0.40 * s, 0.56 * s
    bx, by = cx - 0.12 * s - bw / 2, cy + 0.08 * s - bh / 2
    e = 0.03 * s
    d.rounded_rectangle([bx - e, by - e, bx + bw + e, by + bh + e], radius=0.09 * s, fill=fundo)
    d.rounded_rectangle([bx + bw * 0.32, by - 0.075 * s, bx + bw * 0.68, by + 0.01 * s], radius=0.02 * s, fill=BRANCO)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=0.07 * s, fill=BRANCO)
    m = 0.035 * s
    d.rounded_rectangle([bx + m, by + m, bx + bw - m, by + bh - m], radius=0.045 * s, fill=fundo)
    # carga: 3 barras verdes
    hb = (bh - 2 * m - 4 * 0.025 * s) / 4
    for k in range(3):
        y2 = by + bh - m - 0.025 * s - k * (hb + 0.025 * s)
        d.rounded_rectangle([bx + m + 0.025 * s, y2 - hb, bx + bw - m - 0.025 * s, y2],
                            radius=0.02 * s, fill=VERDE2 if k else VERDE)
    # raio amarelo sobre a bateria
    ux, uy = bx + bw / 2, by + bh / 2
    raio = [(0.05, -0.27), (-0.13, 0.03), (-0.01, 0.03), (-0.06, 0.27), (0.13, -0.05), (0.01, -0.05)]
    d.polygon([(ux + a * s, uy + b * s) for a, b in raio], fill=SOL, outline=fundo, width=max(1, round(0.015 * s)))


def icone(lado=1024):
    base = degrade(lado, lado, NOITE2, NOITE).convert("RGBA")
    masc = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(masc).rounded_rectangle([0, 0, lado - 1, lado - 1], radius=lado * 0.22, fill=255)
    # brilho suave no topo
    brilho = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    ImageDraw.Draw(brilho).ellipse([-0.3 * lado, -0.9 * lado, 1.3 * lado, 0.45 * lado], fill=(255, 255, 255, 22))
    base = Image.alpha_composite(base, brilho)
    d = ImageDraw.Draw(base)
    desenhar_simbolo(d, lado / 2, lado / 2, lado, (22, 38, 66))
    out = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    out.paste(base, (0, 0), masc)
    return out


def painel_lateral(w, h, escuro):
    fundo = NOITE if escuro else (6, 78, 59)
    img = degrade(w, h, NOITE2 if escuro else (5, 150, 105), fundo).convert("RGBA")
    d = ImageDraw.Draw(img)
    # ondas de "curva de carga" decorativas
    import math
    for k, (cor, alfa) in enumerate([(SOL, 70), (VERDE2, 90), (BRANCO, 40)]):
        camada = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dc = ImageDraw.Draw(camada)
        pts = [(x, h * (0.91 + 0.03 * k) - h * 0.04 * math.sin(math.pi * x / w * (1.2 + 0.3 * k) + k))
               for x in range(0, w + 1, max(1, w // 80))]
        dc.line(pts, fill=cor + (alfa,), width=max(2, w // 60))
        img = Image.alpha_composite(img, camada)
    d = ImageDraw.Draw(img)
    s = w * 0.78
    simbolo = icone(round(s))
    img.alpha_composite(simbolo, (round((w - s) / 2), round(h * 0.16)))
    f1 = ImageFont.truetype(FONTE, round(w * 0.16))
    f2 = ImageFont.truetype(FONTE_N, round(w * 0.075))
    for txt, f, y, cor in [("BESS", f1, 0.16 * h + s + w * 0.08, BRANCO),
                           ("GT-06 · IA 2026.2", f2, 0.16 * h + s + w * 0.30, SOL),
                           ("POLI / UPE", f2, 0.16 * h + s + w * 0.41, (203, 213, 225))]:
        tw = d.textlength(txt, font=f)
        d.text(((w - tw) / 2, y), txt, font=f, fill=cor)
    return img.convert("RGB")


def main():
    OUT.mkdir(exist_ok=True)
    ic = icone()
    ic.save(OUT / "bess_gt06.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    ic.resize((512, 512), Image.LANCZOS).save(OUT / "icone_512.png")
    # Inno Setup: lista de tamanhos, ele escolhe pelo DPI (100% .. 250%)
    for esc in (100, 150, 200, 250):
        w, h = round(164 * esc / 100), round(314 * esc / 100)
        painel_lateral(w, h, False).save(OUT / f"lateral_{esc}.bmp")
        painel_lateral(w, h, True).save(OUT / f"lateral_escuro_{esc}.bmp")
        q = round(55 * esc / 100)
        for nome, cor in (("pequena", (255, 255, 255, 255)), ("pequena_escuro", (32, 32, 32, 255))):
            Image.alpha_composite(Image.new("RGBA", ic.size, cor), ic) \
                .resize((q, q), Image.LANCZOS).convert("RGB").save(OUT / f"{nome}_{esc}.bmp")
    # autoteste: ícone tem 7 tamanhos e o canto é transparente
    chk = Image.open(OUT / "bess_gt06.ico")
    assert len(chk.info["sizes"]) == 7, chk.info["sizes"]
    assert ic.getpixel((2, 2))[3] == 0
    print("ok", OUT)


if __name__ == "__main__":
    main()
