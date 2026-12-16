"""Gera assets/print.png e assets/demo.gif (PIL), espelhando a UI real:
dashboard verde-campo escuro, acento lima, campo desenhado com escalação."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[1]
BG, CARTAO, LIMA, TEXTO, MUTED = (4, 18, 10), (10, 40, 22), (163, 230, 53), (231, 246, 233), (159, 199, 168)


def fonte(tamanho, negrito=False):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
                    else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        try:
            return ImageFont.truetype(caminho, tamanho)
        except OSError:
            pass
    return ImageFont.load_default()


def quadro(passo=11):
    img = Image.new("RGB", (1200, 760), BG)
    d = ImageDraw.Draw(img)
    d.text((48, 36), "ARA 257 · Esportes em Equipe", font=fonte(38, True), fill=TEXTO)
    d.text((48, 88), "Times amadores, treinos e campeonatos — local e privado",
           font=fonte(20), fill=MUTED)
    for i, rotulo in enumerate(["Escalação", "Tabela", "Treinos", "Analisar"]):
        x = 760 + i * 104
        d.rounded_rectangle([x, 40, x + 96, 78], 19, fill=LIMA if i == 0 else CARTAO,
                            outline=(47, 125, 79))
        d.text((x + 12, 50), rotulo, font=fonte(15, i == 0), fill=(16, 36, 15) if i == 0 else TEXTO)
    for i, (valor, rotulo) in enumerate([("14", "jogadores"), ("83,6%", "frequência média"),
                                         ("31", "gols do elenco")]):
        x = 48 + i * 220
        d.rounded_rectangle([x, 130, x + 200, 232], 24, fill=CARTAO, outline=(36, 92, 56))
        d.text((x + 22, 146), valor, font=fonte(46, True), fill=LIMA)
        d.text((x + 22, 202), rotulo, font=fonte(16), fill=MUTED)
    # campo desenhado
    cx, cy, cw, ch = 48, 260, 660, 450
    for i in range(12):
        d.rectangle([cx + i * cw // 12, cy, cx + (i + 1) * cw // 12, cy + ch],
                    fill=(13, 61, 30) if i % 2 == 0 else (10, 52, 25))
    d.rounded_rectangle([cx, cy, cx + cw, cy + ch], 18, outline=(217, 249, 157), width=3)
    d.rectangle([cx + 16, cy + 16, cx + cw - 16, cy + ch - 16], outline=(255, 255, 255))
    d.line([cx + cw // 2, cy + 16, cx + cw // 2, cy + ch - 16], fill=(255, 255, 255), width=2)
    d.ellipse([cx + cw // 2 - 58, cy + ch // 2 - 58, cx + cw // 2 + 58, cy + ch // 2 + 58],
              outline=(255, 255, 255), width=2)
    jogadores = [("GOL", 8, 50), ("DEF", 26, 18), ("DEF", 28, 40), ("DEF", 28, 62),
                 ("DEF", 26, 84), ("MEI", 48, 28), ("MEI", 52, 52), ("MEI", 48, 76),
                 ("ATA", 76, 20), ("ATA", 84, 50), ("ATA", 76, 80)]
    for pos, px, py in jogadores[:passo]:
        x, y = cx + cw * px // 100, cy + ch * py // 100
        d.ellipse([x - 24, y - 24, x + 24, y + 24], fill=LIMA)
        d.text((x - 16, y - 9), pos, font=fonte(14, True), fill=(16, 36, 15))
    # tabela
    tx = 740
    d.rounded_rectangle([tx, 260, 1152, 710], 24, fill=CARTAO, outline=(36, 92, 56))
    d.text((tx + 26, 284), "Tabela do campeonato", font=fonte(24, True), fill=TEXTO)
    linhas = [("1º Estrela do Bairro", "7 pts"), ("2º Real da Vila", "5 pts"),
              ("3º Atlético do Parque", "2 pts"), ("4º União da Praça", "1 pt")]
    for i, (nome, pts) in enumerate(linhas):
        y = 340 + i * 62
        cor = LIMA if i == 0 else TEXTO
        d.text((tx + 26, y), nome, font=fonte(19, i == 0), fill=cor)
        d.text((tx + 300, y), pts, font=fonte(19, True), fill=cor)
        d.line([tx + 26, y + 38, tx + 386, y + 38], fill=(36, 92, 56))
    d.text((tx + 26, 610), "Próximo treino: 2026-12-17", font=fonte(18), fill=MUTED)
    d.text((tx + 26, 640), "saída de bola · campo da praça", font=fonte(18), fill=MUTED)
    return img


def main():
    (RAIZ / "assets").mkdir(exist_ok=True)
    quadro().save(RAIZ / "assets" / "print.png")
    quadros = [quadro(p) for p in (1, 5, 8, 11, 11)]
    quadros[0].save(RAIZ / "assets" / "demo.gif", save_all=True,
                    append_images=quadros[1:], duration=700, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
