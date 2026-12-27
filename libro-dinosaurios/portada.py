"""Arma la portada completa para KDP (contraportada + lomo + portada) en espanol e ingles.

Pon la imagen a color en portada.png (cuadrada) y ejecuta:  python portada.py
-> salida/portada_es.pdf y salida/portada_en.pdf
Medidas: tapa blanda 8.5x11 in, papel blanco, con sangrado. Si cambia el numero de paginas, cambia PAGES.
"""
import math, os
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from dibujar import DPI, OUT, HERE, find

PAGES = 80
TRIM_W, TRIM_H, BLEED = 8.5, 11, 0.125
SPINE = PAGES * 0.002252                       # grosor del papel blanco de KDP
W = round((2 * TRIM_W + SPINE + 2 * BLEED) * DPI)
H = round((TRIM_H + 2 * BLEED) * DPI)
px = lambda inch: round(inch * DPI)
FRONT_X = px(BLEED + TRIM_W + SPINE)           # donde empieza la portada
SAFE = px(BLEED + 0.375)                       # nada importante cerca del borde de corte

SKY, SKY2, NAVY, SUN, GRASS = (92, 196, 255), (60, 170, 245), (25, 35, 85), (255, 214, 0), (120, 205, 80)
RAINBOW = [(255, 82, 82), (255, 159, 28), (255, 214, 0), (76, 201, 90), (30, 144, 255), (171, 71, 188)]
BLACK_FONT = "C:/Windows/Fonts/ariblk.ttf"
BOLD_FONT = "C:/Windows/Fonts/arialbd.ttf"

TEXT = {
    "es": dict(top="Mi Gran Libro de", big="DINOSAURIOS", bottom="para Colorear",
               sub="40 dibujos grandes y fáciles  •  3 a 5 años",
               back=["¡Ruge, colorea y aprende!", "",
                     "• 40 dinosaurios grandes y simpáticos",
                     "• Líneas gruesas para manos pequeñas",
                     "• Una sola cara impresa: el color no traspasa",
                     "• El nombre de cada dinosaurio para aprender jugando"]),
    "en": dict(top="My Big", big="DINOSAUR", bottom="Coloring Book",
               sub="40 big & easy pages  •  Ages 3-5",
               back=["Roar, color and learn!", "",
                     "• 40 big, friendly dinosaurs",
                     "• Thick lines for little hands",
                     "• Single-sided pages: no bleed-through",
                     "• Each dinosaur's name to learn while playing"]),
}


def fit(d, text, path, max_w, start):
    """La fuente mas grande (desde start) en la que el texto cabe en max_w."""
    size = start
    while size > 20:
        f = ImageFont.truetype(path, size)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return ImageFont.truetype(path, size)


def center(d, cx, y, text, f, fill, stroke=12):
    w = d.textlength(text, font=f)
    d.text((cx - w / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=NAVY)
    return y + f.size * 1.15


def rainbow(d, cx, y, text, f):
    """Cada letra de un color, con borde blanco grueso por fuera y azul oscuro por dentro."""
    x0 = cx - d.textlength(text, font=f) / 2
    xs = [x0 + d.textlength(text[:i], font=f) for i in range(len(text))]
    for x, ch in zip(xs, text):
        d.text((x, y), ch, font=f, fill="white", stroke_width=32, stroke_fill="white")
    for i, (x, ch) in enumerate(zip(xs, text)):
        d.text((x, y), ch, font=f, fill=RAINBOW[i % len(RAINBOW)], stroke_width=14, stroke_fill=NAVY)
    return y + f.size * 1.2


def cutout(art):
    """Mascara que quita el fondo blanco del dibujo (relleno desde las esquinas); lo de dentro queda."""
    a = art.copy()
    for c in ((0, 0), (a.width - 1, 0), (0, a.height - 1), (a.width - 1, a.height - 1)):
        ImageDraw.floodfill(a, c, (255, 0, 255), thresh=60)
    r, g, b = (ch.point(lambda v, k=k: 255 if (v > 250 if k != 1 else v < 5) else 0).convert("1")
               for k, ch in enumerate(a.split()))
    return ImageChops.invert(ImageChops.logical_and(ImageChops.logical_and(r, g), b).convert("L"))


def cover(lang, art):
    t = TEXT[lang]
    img = Image.new("RGB", (W, H), SKY)
    d = ImageDraw.Draw(img)
    fw = W - FRONT_X                            # ancho de la portada con sangrado
    cx = FRONT_X + (fw - px(BLEED)) / 2         # centro de la portada sin contar el sangrado
    tw = fw - px(BLEED) - 2 * (SAFE - px(BLEED))

    # medidas de la portada
    f_top, f_big = fit(d, t["top"], BLACK_FONT, tw, 170), fit(d, t["big"], BLACK_FONT, tw - 60, 400)
    f_bot, f_sub = fit(d, t["bottom"], BLACK_FONT, tw, 170), fit(d, t["sub"], BOLD_FONT, tw - 160, 90)
    art_top = SAFE + f_top.size * 1.15 + f_big.size * 1.2 + f_bot.size * 1.15
    pill_y = H - SAFE - f_sub.size * 1.6
    box = int(min(tw, pill_y - art_top - px(0.1)))
    acy = art_top + box / 2

    # fondo: rayos de sol en la portada, cielo en lomo y contraportada, colina de pasto en todo
    for k in range(28):
        a0, a1 = math.radians(k * 360 / 28), math.radians((k + 0.5) * 360 / 28)
        d.polygon([(cx, acy), (cx + 3 * H * math.cos(a0), acy + 3 * H * math.sin(a0)),
                   (cx + 3 * H * math.cos(a1), acy + 3 * H * math.sin(a1))], fill=SKY2)
    d.rectangle((0, 0, FRONT_X, H), fill=SKY)
    hill = art_top + box - px(0.45)
    d.ellipse((cx - 2 * W, hill, cx + 2 * W, hill + 8 * H),
              fill=GRASS, outline=NAVY, width=12)  # colina casi plana, con la cima bajo el dinosaurio

    # portada
    y = center(d, cx, SAFE, t["top"], f_top, "white")
    y = rainbow(d, cx, y, t["big"], f_big)
    center(d, cx, y, t["bottom"], f_bot, "white")
    a = art.resize((box, box), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=4, percent=120, threshold=2))  # devuelve nitidez al agrandar
    img.paste(a, (int(cx - box / 2), int(art_top)), cutout(a))
    pw = d.textlength(t["sub"], font=f_sub) + 120
    d.rounded_rectangle((cx - pw / 2, pill_y, cx + pw / 2, pill_y + f_sub.size * 1.5),
                        radius=f_sub.size, fill=SUN, outline=NAVY, width=10)
    center(d, cx, pill_y + f_sub.size * 0.2, t["sub"], f_sub, NAVY, stroke=0)

    # contraportada en un panel blanco (KDP pone el codigo de barras abajo a la derecha: esa zona queda libre)
    f1, f2 = ImageFont.truetype(BLACK_FONT, 110), ImageFont.truetype(BOLD_FONT, 70)
    s = px(2.2)
    bx, by = SAFE, SAFE + px(0.35)
    panel_bottom = by + f1.size * 1.4 + (len(t["back"]) - 1) * f2.size * 1.4 + px(0.3) + s + px(0.35)
    d.rounded_rectangle((SAFE - px(0.2), SAFE, px(BLEED + TRIM_W) - SAFE + px(0.2), panel_bottom),
                        radius=px(0.3), fill="white", outline=NAVY, width=10)
    for i, line in enumerate(t["back"]):
        f = f1 if i == 0 else f2
        d.text((bx, by), line, font=f, fill=RAINBOW[0] if i == 0 else NAVY)
        by += f.size * 1.4
    for k, i in enumerate((1, 22, 37)):
        th = Image.open(find(i)).convert("RGB").resize((s, s), Image.LANCZOS)
        x, ty = bx + k * (s + px(0.25)), int(by + px(0.3))
        img.paste(th, (x, ty))
        d.rectangle((x, ty, x + s, ty + s), outline=NAVY, width=8)
    return img


def build():
    art = Image.open(os.path.join(HERE, "portada.png")).convert("RGB")
    os.makedirs(OUT, exist_ok=True)
    for lang in TEXT:
        img = cover(lang, art)
        assert img.size == (W, H)
        img.save(os.path.join(OUT, f"portada_{lang}.pdf"), resolution=DPI)
        img.resize((W // 4, H // 4)).save(os.path.join(OUT, f"portada_{lang}_vista.png"))
        print("ok", f"portada_{lang}.pdf", f"{W / DPI:.3f} x {H / DPI:.3f} in")


if __name__ == "__main__":
    build()
