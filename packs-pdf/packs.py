"""Arma los dos packs PDF en A4 con los dibujos de los libros:  python packs.py"""
import math, os, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

AUTOR = os.environ.get("AUTOR", "Tu nombre")  # el nombre que sale en la portadilla: ponlo en la variable AUTOR
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, M = 2480, 3508, 170  # A4 a 300 DPI
GRIS = 185
FORMAS = ["círculo", "cuadrado", "triángulo", "rectángulo", "estrella"]
LIBRO = {"d": "dinosaurios", "v": "vehiculos", "u": "unicornios"}

DINOS = [("d1", "Tiranosaurio Rex"), ("d2", "Triceratops"), ("d3", "Estegosaurio"), ("d4", "Braquiosaurio"),
         ("d5", "Velocirraptor"), ("d6", "Anquilosaurio"), ("d7", "Pterodáctilo"), ("d8", "Espinosaurio"),
         ("d12", "Plesiosaurio"), ("d16", "Apatosaurio"), ("d21", "¡Hola, bebé T-Rex!"), ("d22", "¡A jugar!"),
         ("d24", "¡Globos!"), ("d25", "Mamá y bebé"), ("d27", "El nido"), ("d28", "El volcán"),
         ("d30", "Buenas noches"), ("d31", "¡Feliz cumpleaños!"), ("d34", "¡En patineta!"), ("d37", "Dino astronauta")]
AUTOS = [("v1", "Camión Volquete"), ("v2", "Camión de Bomberos"), ("v3", "Tractor"), ("v4", "Excavadora"),
         ("v5", "Tren"), ("v6", "Avión"), ("v7", "Helicóptero"), ("v8", "Ambulancia"), ("v9", "Auto de Policía"),
         ("v10", "Autobús Escolar"), ("v11", "Cohete"), ("v12", "Barco"), ("v13", "Submarino"),
         ("v14", "Auto de Carreras"), ("v15", "Camión Monstruo"), ("v16", "Hormigonera"),
         ("v20", "Camión de Helados"), ("v23", "Globo Aerostático"), ("v33", "Nave Espacial"), ("v37", "Barco Pirata")]


@lru_cache(None)
def F(size, name="comicbd"):
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}.ttf", size)


@lru_cache(None)
def art(code):
    if code == "oruga":
        im = Image.new("L", (1000, 560), 255); d = ImageDraw.Draw(im)
        for x, y in ((820, 370), (660, 330), (500, 370), (340, 330)):
            for k in (-35, 35):
                d.line((x + k, y + 80, x + k, y + 165), fill=0, width=16)
            d.ellipse((x - 110, y - 110, x + 110, y + 110), fill=255, outline=0, width=16)
        for a, b in ((130, 60), (270, 60)):
            d.line((200, 180, a, b), fill=0, width=16); d.ellipse((a - 24, b - 24, a + 24, b + 24), fill=0)
        d.ellipse((50, 130, 350, 430), fill=255, outline=0, width=16)
        for x in (140, 250):
            d.ellipse((x - 20, 220, x + 20, 280), fill=0)
        d.arc((140, 260, 260, 360), 15, 165, fill=0, width=14)
    else:
        im = Image.open(os.path.join(HERE, "..", "libro-" + LIBRO[code[0]], "dibujos", f"{int(code[1:]):02d}.png")).convert("L")
        im = im.point(lambda v: 255 if v > 150 else 0)
    return im.crop(im.point(lambda v: 255 - v).getbbox())


def sombra(code):
    a = art(code); g = Image.new("L", (a.width + 20, a.height + 20), 255); g.paste(a, (10, 10))
    ImageDraw.floodfill(g, (0, 0), 128)
    return g.point(lambda v: 255 if v == 128 else 0)


def put(im, a, cx, cy, w, h):
    s = min(w / a.width, h / a.height)
    a = a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS)
    im.paste(a, (round(cx - a.width / 2), round(cy - a.height / 2)))


def txt(d, x, y, s, size, **k):
    d.text((x, y), s, font=F(size), **{"fill": 0, "anchor": "mm", **k})


def dash(d, pts, w=9, on=26, off=22):
    """Linea punteada por una lista de puntos."""
    pos = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); t = 0
        while t < L:
            r = pos % (on + off); paso = min((on - r) if r < on else (on + off - r), L - t)
            if r < on:
                a, b = t / L, (t + paso) / L
                d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=0, width=w)
            t += max(paso, 1e-3); pos += max(paso, 1e-3)


def forma(k, cx, cy, r):
    if k == "círculo":
        p = [(cx + r * math.cos(a / 40 * math.tau), cy + r * math.sin(a / 40 * math.tau)) for a in range(40)]
    elif k == "cuadrado":
        q = r * .88; p = [(cx - q, cy - q), (cx + q, cy - q), (cx + q, cy + q), (cx - q, cy + q)]
    elif k == "rectángulo":
        p = [(cx - r, cy - r * .55), (cx + r, cy - r * .55), (cx + r, cy + r * .55), (cx - r, cy + r * .55)]
    elif k == "triángulo":
        p = [(cx, cy - r), (cx + r, cy + r * .8), (cx - r, cy + r * .8)]
    else:
        p = [(cx + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5),
              cy - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5)) for i in range(10)]
    return p + [p[0]]


def ficha(titulo, orden):
    im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
    txt(d, M, 150, "Nombre:", 60, anchor="ls"); d.line((M + 260, 155, 1620, 155), fill=0, width=4)
    txt(d, 1680, 150, "Fecha:", 60, anchor="ls"); d.line((1880, 155, W - M, 155), fill=0, width=4)
    txt(d, W / 2, 300, titulo, 130); txt(d, W / 2, 430, orden, 66)
    return im, d


def renglon(d, y, letras, llenos, size=230):
    """Renglon con letras grises para repasar; el resto queda vacio para escribir."""
    d.line((M, y, W - M, y), fill=0, width=5)
    dash(d, [(M, y - size * .55), (W - M, y - size * .55)], 3, 14, 18)
    paso = (W - 2 * M) / len(letras)
    for i, l in enumerate(letras[:llenos]):
        txt(d, M + paso * (i + .5), y, l, size, anchor="ms", fill=GRIS)


def vocal(v, code, palabra):
    im, d = ficha(f"La vocal {v}", "Colorea, repasa las letras grises y sigue tú.")
    d.text((640, 900), v + v.lower(), font=F(620), anchor="mm", fill=255, stroke_width=12, stroke_fill=0)
    put(im, art(code), 1740, 870, 900, 620); txt(d, 1740, 1280, palabra, 120)
    for i in range(6):
        renglon(d, 1700 + i * 310, [v, v.lower()] * 4, (8, 8, 6, 4, 2, 0)[i])
    return im


def numero(n, nombre, code):
    im, d = ficha(f"El número {n}", "Cuenta y colorea los dibujos. Luego repasa el número.")
    d.text((560, 960), str(n), font=F(760 if n < 10 else 600), anchor="mm", fill=255, stroke_width=12, stroke_fill=0)
    txt(d, 560, 1440, nombre, 130)
    cols = 1 if n == 1 else 2 if n <= 4 else 3 if n <= 9 else 4
    filas = math.ceil(n / cols); cw, ch = 1300 / cols, 980 / filas
    for i in range(n):
        put(im, art(code), 1030 + cw * (i % cols + .5), 540 + ch * (i // cols + .5), cw * .86, ch * .86)
    for i in range(5):
        renglon(d, 1890 + i * 320, [str(n)] * (8 if n < 10 else 6), (8, 8, 4, 2, 0)[i])
    return im


def trazo(tipo, titulo, a, b):
    im, d = ficha(titulo, "Repasa las líneas punteadas con tu lápiz.")
    if tipo == "vertical":
        for i in range(5):
            x = M + 214 + i * 428
            put(im, art(a), x, 720, 350, 330); put(im, art(b), x, 3080, 350, 330)
            dash(d, [(x, 930), (x, 2870)], 12, 34, 28)
        return im
    for i in range(5):
        y = 780 + i * 570; x0, x1 = 650, 1840
        put(im, art(a), 390, y, 400, 400); put(im, art(b), 2100, y, 400, 400)
        n = 240; amp = 130
        if tipo == "recta":
            p = [(x0, y), (x1, y)]
        elif tipo == "zigzag":
            p = [(x0 + (x1 - x0) * k / 8, y + (amp if k % 2 == 0 else -amp)) for k in range(9)]
        elif tipo == "onda":
            p = [(x0 + (x1 - x0) * k / n, y - amp * math.sin(k / n * 4 * math.tau)) for k in range(n + 1)]
        else:  # bucles
            p = [(x0 + 90 + (x1 - x0 - 180) * k / n - 95 * math.sin(k / n * 5 * math.tau),
                  y + amp * math.cos(k / n * 5 * math.tau)) for k in range(n + 1)]
        dash(d, p, 12, 34, 28)
    return im


def hoja_forma(k, rnd):
    art_ = "la" if k == "estrella" else "el"
    im, d = ficha(f"{art_.capitalize()} {k}", f"Repasa {art_} {k} grande.")
    dash(d, forma(k, W / 2, 1090, 520), 16, 44, 34)
    txt(d, W / 2, 1850, f"Colorea solo {'las' if k == 'estrella' else 'los'} {k}s.", 80)
    kinds = [k] * 5 + [f for f in FORMAS if f != k] * 2; kinds = kinds[:12]; rnd.shuffle(kinds)
    for i, f in enumerate(kinds):
        d.line(forma(f, M + 267 + i % 4 * 535, 2130 + i // 4 * 450, 175), fill=0, width=13, joint="curve")
    return im


def fila_de(im, code, n, x, y, w, h, ancho=3):
    cols = min(n, 5); filas = math.ceil(n / 5); lado = min(w / max(cols, ancho), h / filas)
    for i in range(n):
        r = i // 5; en = min(5, n - r * 5)
        put(im, art(code), x + w / 2 + (i % 5 - (en - 1) / 2) * lado, y + (r - (filas - 1) / 2) * lado, lado * .88, lado * .88)


def contar(items, rnd):
    im, d = ficha("¿Cuántos hay?", "Cuenta y encierra el número correcto.")
    for i, (code, n) in enumerate(items):
        y = 880 + i * 680
        d.rounded_rectangle((M, y - 300, W - M, y + 300), 50, outline=0, width=6)
        fila_de(im, code, n, M + 40, y, 1360, 540)
        ops = {n} | set(rnd.sample([x for x in range(max(1, n - 2), min(10, n + 2) + 1) if x != n], 2)); ops = sorted(ops)
        assert n in ops and len(ops) == 3
        for j, o in enumerate(ops):
            txt(d, 1660 + j * 230, y, str(o), 170)
    return im


def sumar(items):
    im, d = ficha("Sumo con dibujos", "Cuenta, suma y escribe el resultado.")
    for i, (code, a, b) in enumerate(items):
        assert a + b <= 10 and max(a, b) <= 5
        y = 880 + i * 680
        d.rounded_rectangle((M, y - 300, W - M, y + 300), 50, outline=0, width=6)
        k = max(a, b, 3)  # mismo tamano en los dos grupos
        fila_de(im, code, a, 200, y - 80, 800, 330, k); fila_de(im, code, b, 1120, y - 80, 800, 330, k)
        for x, s in ((600, a), (1060, "+"), (1520, b), (1965, "=")):
            txt(d, x, y + 190, str(s), 150)
        d.rounded_rectangle((2040, y - 60, 2270, y + 230), 30, outline=0, width=8)
    return im


def sombras(codes, rnd):
    im, d = ficha("Busca su sombra", "Une con una línea cada dibujo con su sombra.")
    orden = codes[:]
    while any(a == b for a, b in zip(orden, codes)):
        rnd.shuffle(orden)
    for i in range(4):
        y = 850 + i * 690
        put(im, art(codes[i]), 520, y, 640, 560); put(im, sombra(orden[i]), 1960, y, 640, 560)
        for x in (930, 1550):
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=0)
    return im


def patron(filas):
    im, d = ficha("¿Qué sigue?", "Mira el orden y dibuja la figura que falta.")
    for i, f in enumerate(filas):
        y = 830 + i * 560
        for j in range(5):
            d.line(forma(FORMAS[f[j % len(f)]], 350 + j * 370, y, 145), fill=0, width=13, joint="curve")
        x = 350 + 5 * 370 - 20
        dash(d, [(x - 165, y - 175), (x + 165, y - 175), (x + 165, y + 175), (x - 165, y + 175), (x - 165, y - 175)], 7)
    return im


def fichas():
    r = random.Random(7)
    out = [trazo("recta", "Líneas rectas", "v14", "v33"), trazo("vertical", "De arriba a abajo", "v23", "u26"),
           trazo("zigzag", "Zigzag", "d1", "d27"), trazo("onda", "Olas", "v24", "u29"), trazo("bucle", "Bucles", "v7", "v6")]
    out += [vocal(*v) for v in (("A", "v6", "Avión"), ("E", "u26", "Estrella"), ("I", "d14", "Iguanodonte"),
                                ("O", "oruga", "Oruga"), ("U", "u1", "Unicornio"))]
    nombres = "uno dos tres cuatro cinco seis siete ocho nueve diez".split()
    out += [numero(i + 1, nombres[i], c) for i, c in enumerate(("u6", "d4", "v3", "u19", "v14", "u25", "d2", "u26", "v12", "u39"))]
    out += [hoja_forma(k, r) for k in FORMAS]
    out += [contar(x, r) for x in ([("u29", 3), ("v1", 5), ("d3", 2), ("u34", 4)], [("v13", 4), ("u1", 6), ("d21", 3), ("v9", 5)],
                                   [("u14", 7), ("d4", 5), ("v24", 6), ("u25", 8)], [("v10", 9), ("u39", 7), ("d30", 6), ("v2", 8)],
                                   [("d1", 10), ("u19", 8), ("v5", 9), ("u21", 7)])]
    out += [sumar(x) for x in ([("u26", 1, 1), ("v3", 2, 1), ("d2", 1, 3), ("u25", 2, 2)], [("v12", 3, 1), ("u29", 2, 3), ("d4", 1, 4), ("v9", 3, 2)],
                               [("u19", 3, 3), ("v1", 4, 2), ("d21", 1, 5), ("u1", 4, 1)], [("v14", 4, 3), ("u39", 5, 2), ("d3", 3, 4), ("v8", 4, 4)],
                               [("u34", 5, 3), ("v33", 4, 5), ("d30", 5, 5), ("u14", 5, 4)])]
    out += [sombras(x, r) for x in (["d1", "u29", "v3", "u25"], ["u19", "v14", "d4", "u1"], ["v7", "d6", "u9", "v12"])]
    out += [patron([(0, 1), (2, 0), (4, 1), (3, 2), (0, 4)]), patron([(0, 0, 1), (0, 1, 2), (4, 4, 0), (3, 1, 0), (2, 2, 4)])]
    assert len(out) == 40
    for i, p in enumerate(out, 1):
        txt(ImageDraw.Draw(p), W / 2, H - 90, str(i), 50)
    return out


def colorear():
    out = []
    for code, nombre in DINOS + AUTOS:
        im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
        put(im, art(code), W / 2, 1500, 2080, 2350)
        s = 190
        while d.textlength(nombre, font=F(s, "arialbd")) > W - 2 * M:
            s -= 5
        d.text((W / 2, 3080), nombre, font=F(s, "arialbd"), anchor="mm", fill=255, stroke_width=9, stroke_fill=0)
        out.append(im)
    assert len(out) == 40
    return out


def tapa(color, color2, arriba, grandes, abajo, imgs):
    im = Image.new("RGB", (W, H), color); d = ImageDraw.Draw(im)
    for i in range(0, 36, 2):
        a, b = i * math.tau / 36, (i + 1) * math.tau / 36
        d.polygon([(W / 2, 2100), (W / 2 + 4000 * math.cos(a), 2100 + 4000 * math.sin(a)), (W / 2 + 4000 * math.cos(b), 2100 + 4000 * math.sin(b))], fill=color2)
    borde = dict(fill="white", stroke_width=22, stroke_fill=(25, 35, 90), anchor="mm")
    d.text((W / 2, 230), arriba, font=F(140, "ariblk"), **borde)
    y = 480
    for g in grandes:
        s = 330
        while d.textlength(g, font=F(s, "ariblk")) > W - 260:
            s -= 5
        d.text((W / 2, y), g, font=F(s, "ariblk"), **{**borde, "fill": (255, 225, 40)}); y += 330
    for a, (x0, y0, x1, y1) in imgs:
        d.rounded_rectangle((x0, y0, x1, y1), 60, fill="white", outline=(25, 35, 90), width=14)
        a = a.convert("RGBA"); s = min((x1 - x0 - 70) / a.width, (y1 - y0 - 70) / a.height)
        a = a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS)
        im.paste(a, (round((x0 + x1 - a.width) / 2), round((y0 + y1 - a.height) / 2)), a)
    d.rounded_rectangle((200, 3090, W - 200, 3370), 140, fill="white", outline=(25, 35, 90), width=14)
    s = 100
    while d.textlength(abajo, font=F(s, "arialbd")) > W - 540:
        s -= 2
    d.text((W / 2, 3230), abajo, font=F(s, "arialbd"), fill=(25, 35, 90), anchor="mm")
    return im


def info(lineas):
    im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
    txt(d, W / 2, 500, "¡Gracias por tu compra!", 150)
    for i, l in enumerate(lineas):
        txt(d, W / 2, 900 + i * 170, l, 72)
    txt(d, W / 2, 3200, AUTOR, 60)
    return im


def guardar(nombre, paginas, dpi):
    paginas = [p.resize((round(W * dpi / 300), round(H * dpi / 300)), Image.LANCZOS) if dpi != 300 else p for p in paginas]
    f = os.path.join(HERE, nombre)
    paginas[0].save(f, save_all=True, append_images=paginas[1:], resolution=dpi, quality=85)
    paginas[0].save(f.replace('.pdf', '-portada.png'))  # sirve como foto para vender
    print(nombre, len(paginas), "paginas", round(os.path.getsize(f) / 1e6, 1), "MB")


if __name__ == "__main__":
    libro = lambda b: Image.open(os.path.join(HERE, "..", "libro-" + b, "portada.png"))
    comun = ["Imprime en hojas A4, a tamaño completo.", "Puedes imprimir solo las páginas que quieras,", "todas las veces que quieras.", ""]
    licencia = ["Prohibido revender o compartir este archivo."]
    guardar("pack-dinosaurios-y-vehiculos.pdf",
            [tapa((40, 170, 235), (90, 200, 250), "40 dibujos para colorear", ["DINOSAURIOS", "Y VEHÍCULOS"], "PDF para imprimir en A4  •  3 a 6 años",
                  [(libro("dinosaurios"), (150, 1080, 1390, 2130)), (libro("vehiculos"), (1090, 1960, 2330, 3010))])]
            + [info(comun + ["Es para uso personal, en casa o en tu aula."] + licencia)] + colorear(), 200)
    fs = fichas()
    guardar("pack-fichas-de-inicial.pdf",
            [tapa((255, 130, 60), (255, 160, 80), "40 fichas para imprimir", ["FICHAS", "DE INICIAL"], "Trazos • Vocales • Números • Formas • Sumas",
                  [(fs[i], b) for i, b in ((5, (150, 1070, 1200, 2520)), (12, (1280, 1070, 2330, 2520)), (30, (715, 1590, 1765, 3040)))])]
            + [info(["Trazos: 1 a 5", "Vocales: 6 a 10", "Números: 11 a 20", "Formas: 21 a 25", "Contar: 26 a 30", "Sumas: 31 a 35", "Sombras y secuencias: 36 a 40", ""]
                    + comun + ["Es para uso personal, en casa o en tu aula."] + licencia)] + fs, 200)
    for n, ps in (("colorear", None), ("fichas", fs)):  # hojas de revision
        ps = ps or colorear(); s = Image.new("L", (2480, 2210), 128)
        for i, p in enumerate(ps):
            s.paste(p.resize((300, 424)), (i % 8 * 310 + 5, i // 8 * 440 + 8))
        s.save(os.path.join(HERE, f"vista-{n}.png"))
