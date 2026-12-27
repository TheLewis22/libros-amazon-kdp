"""Sopa de letras para ninos de 6 a 8 anos, con adivinanzas y dibujos para colorear.

  python libro.py generar   -> crea con Codex (ChatGPT) los dibujos que falten y copia los reutilizados
  python libro.py armar     -> salida/libro_es.pdf (vectorial, 8.5x11 in, sin sangrado)
  python libro.py portada   -> salida/portada_es.pdf (despues de "armar": usa su numero de paginas)
Para repetir un dibujo, borralo de dibujos/ y vuelve a ejecutar "generar".
"""
import io
import os
import random
import shutil
import subprocess
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor

AUTOR = os.environ.get("AUTOR", "Tu nombre")  # el nombre que sale en la portadilla: ponlo en la variable AUTOR
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "libro-dinosaurios"))
import dibujar
from temas import TEMAS

IN, OUT = os.path.join(HERE, "dibujos"), os.path.join(HERE, "salida")
PEDIDO = ("Use your built-in image generation tool exactly once (do not draw with code, do not use an API key). Prompt: "
          + dibujar.PROMPT.replace("3-5", "6-8") + ". The whole subject must fit inside the image with a wide empty white margin "
          "on every side, nothing cropped. Correct simple anatomy (normal number of legs, arms, fingers and eyes), an original "
          "design not resembling any known movie or TV character, no stray shapes, no letters, no numbers, no logos. "
          "Save the result as dibujos/{:02d}.png in the current directory. "
          "If image generation is unavailable or a usage limit is reached, say so and stop.")

RIGHT, DOWN, DIAG, DIAG_UP = (0, 1), (1, 0), (1, 1), (-1, 1)
NIVELES = [dict(n=9, dirs=[RIGHT, DOWN], cell=43), dict(n=11, dirs=[RIGHT, DOWN, DIAG], cell=35.5),
           dict(n=13, dirs=[RIGHT, DOWN, DIAG, DIAG_UP], cell=30.5)]
RELLENO = "AAAEEEOOOIIUSSRRNNLLTTDDCCMMPPBGVFHJZÑ"
FEAS = ("CULO PUTA PUTO PENE SEXO COÑO CACA TETA PEDO PIPI MIERDA POLLA VERGA CAGA CAGO MEAR CHOTA PITO VULVA NEGRA PUTAS "
        "TONTO IDIOTA MUERTE MATAR DROGA FUCK SHIT SEX KKK NAZI DICK CUNT PORN ANAL").split()


def llano(w):
    """Quita tildes y dieresis, pero conserva la eñe."""
    return "".join(c if c == "Ñ" else unicodedata.normalize("NFD", c)[0] for c in w)


def lineas(g):
    """Todas las filas, columnas y diagonales, en las 8 direcciones: (letras, celdas)."""
    n = len(g)
    for dr, dc in [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]:
        for r in range(n):
            for c in range(n):
                if 0 <= r - dr < n and 0 <= c - dc < n:
                    continue  # no es el comienzo de la linea
                cells = [(r + dr * k, c + dc * k) for k in range(n) if 0 <= r + dr * k < n and 0 <= c + dc * k < n]
                yield "".join(g[a][b] for a, b in cells), cells


def apariciones(ls, w):
    return {frozenset(cells[i:i + len(w)]) for s, cells in ls if w in s
            for i in range(len(s) - len(w) + 1) if s[i:i + len(w)] == w}


def sopa(words, nivel, seed):
    """Devuelve (cuadricula, {palabra: celdas}); cada palabra aparece exactamente una vez y no se forma ninguna groseria."""
    n, dirs = NIVELES[nivel]["n"], NIVELES[nivel]["dirs"]
    assert all(len(w) <= n for w in words), words
    rnd = random.Random(seed)
    for _ in range(3000):
        base, pos = [[""] * n for _ in range(n)], {}
        # direcciones repartidas por igual: si se elige entre todas las posiciones, casi todo acaba en horizontal
        turno = rnd.sample(dirs, len(dirs)) * len(words)
        for w, (dr, dc) in zip(sorted(words, key=len, reverse=True), turno):
            opciones = []
            for r in range(n):
                for c in range(n):
                    if not (0 <= r + dr * (len(w) - 1) < n and 0 <= c + dc * (len(w) - 1) < n):
                        continue
                    cells = [(r + dr * i, c + dc * i) for i in range(len(w))]
                    if all(base[a][b] in ("", ch) for (a, b), ch in zip(cells, w)):
                        opciones.append(cells)
            if not opciones:
                break
            pos[w] = rnd.choice(opciones)
            for (a, b), ch in zip(pos[w], w):
                base[a][b] = ch
        else:
            puestas = [set(v) for v in pos.values()]
            for _ in range(20):  # otro relleno sobre las mismas palabras
                g = [[ch or rnd.choice(RELLENO) for ch in fila] for fila in base]
                ls = list(lineas(g))
                if (all(apariciones(ls, w) == {frozenset(pos[w])} for w in words)
                        and all(any(x <= p for p in puestas) for f in FEAS for x in apariciones(ls, f))):
                    return g, pos
    raise SystemExit(f"No se pudo armar {words}")


def generar():
    os.makedirs(IN, exist_ok=True)
    cupo = []

    def uno(i):
        dst = os.path.join(IN, f"{i:02d}.png")
        que = TEMAS[i - 1][4]
        if os.path.exists(dst) or len(cupo) >= 4:
            return
        if isinstance(que, tuple):
            shutil.copy(os.path.join(HERE, "..", que[0], "dibujos", f"{que[1]:02d}.png"), dst)
            return
        r = subprocess.run(["codex.cmd", "exec", "--skip-git-repo-check", "--sandbox", "workspace-write", "-"],
                           input=PEDIDO.format(que, i), cwd=HERE, capture_output=True, encoding="utf-8", errors="replace")
        ok = os.path.exists(dst)
        print(f"{i:02d}", "ok" if ok else "FALLO: " + (r.stdout + r.stderr)[-500:], flush=True)
        if not ok:
            cupo.append(i)  # con 4 fallos se supone que se acabo el limite del plan

    with ThreadPoolExecutor(3) as ex:
        list(ex.map(uno, range(1, len(TEMAS) + 1)))
    print("faltan:", [i for i in range(1, len(TEMAS) + 1) if not os.path.exists(os.path.join(IN, f"{i:02d}.png"))])


# ---------------------------------------------------------------- paginas
W, H, M = 612, 792, 54


def armar():
    import math

    import pymupdf
    from PIL import Image

    fuentes = {"b": "C:/Windows/Fonts/arialbd.ttf", "k": "C:/Windows/Fonts/ariblk.ttf", "r": "C:/Windows/Fonts/arial.ttf"}
    F = {k: pymupdf.Font(fontfile=v) for k, v in fuentes.items()}
    doc = pymupdf.open()

    def nueva():
        p = doc.new_page(width=W, height=H)
        for k, v in fuentes.items():
            p.insert_font(fontname="f" + k, fontfile=v)
        return p

    def texto(p, x, y, s, size, f="b", alinear="c", color=0, gris=None):
        w = F[f].text_length(s, size)
        x -= {"c": w / 2, "l": 0, "r": w}[alinear]
        assert x >= M - 20 and x + w <= W - M + 20, (s, x, x + w)
        p.insert_text((x, y), s, fontsize=size, fontname="f" + f, color=(color,) * 3)

    def parrafo(p, x, y, ancho, s, size, f="b", alto=1.3, alinear="l"):
        linea = ""
        for pal in s.split() + [None]:
            prueba = f"{linea} {pal}".strip() if pal else None
            if pal and F[f].text_length(prueba, size) <= ancho:
                linea = prueba
                continue
            texto(p, x + (ancho / 2 if alinear == "c" else 0), y, linea, size, f, alinear)
            y += size * alto
            linea = pal
        return y

    def estrella(p, cx, cy, r, llena=True):
        pts = [(cx + (r if k % 2 == 0 else r * .45) * math.sin(math.pi * k / 5),
                cy - (r if k % 2 == 0 else r * .45) * math.cos(math.pi * k / 5)) for k in range(10)]
        p.draw_polyline(pts, color=(0, 0, 0), fill=(0, 0, 0) if llena else (1, 1, 1), width=1.2, closePath=True)

    def dibujo(p, i, x0, y0, x1, y1):
        im = Image.open(os.path.join(IN, f"{i:02d}.png")).convert("L").point(lambda v: 255 if v > 150 else 0)
        im = im.crop(Image.eval(im, lambda v: 255 - v).getbbox())
        esc = min((x1 - x0) / im.width, (y1 - y0) / im.height)
        w, h = im.width * esc, im.height * esc
        px = (round(w / 72 * 600), round(h / 72 * 600))
        im = im.resize(px, Image.LANCZOS).point(lambda v: 255 if v > 128 else 0).convert("1")  # 600 ppp, linea nitida
        b = io.BytesIO()
        im.save(b, "PNG")
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        p.insert_image(pymupdf.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), stream=b.getvalue())

    def caja(p, x0, y0, x1, y1, r=.05, ancho=1.6):
        p.draw_rect(pymupdf.Rect(x0, y0, x1, y1), color=(0, 0, 0), width=ancho, radius=r)

    def cuadricula(p, g, x0, y0, cell, size, f="b"):
        for r, fila in enumerate(g):
            for c, ch in enumerate(fila):
                texto_x = x0 + cell * (c + .5)
                p.insert_text((texto_x - F[f].text_length(ch, size) / 2, y0 + cell * (r + .5) + size * .36), ch,
                              fontsize=size, fontname="f" + f)

    # 1. portadilla
    p = nueva()
    y = 120
    for s, t in (("SOPA DE LETRAS", 50), ("PARA NIÑOS", 50)):
        texto(p, W / 2, y, s, t, "k")
        y += 58
    texto(p, W / 2, y - 6, "6 a 8 años", 28)
    dibujo(p, 24, 170, 250, 442, 540)
    texto(p, W / 2, 610, "Este libro es de:", 24)
    p.draw_line((130, 665), (482, 665), width=1.5)
    texto(p, W / 2, 735, AUTOR, 14, "r")
    # 2. como se juega
    p = nueva()
    texto(p, W / 2, 95, "¿Cómo se juega?", 36, "k")
    y = 150
    for k, s in enumerate(("Lee las palabras de la lista y búscalas entre las letras.",
                           "Cuando encuentres una, enciérrala y marca su casilla.",
                           "Resuelve la adivinanza. ¡La respuesta también está escondida en la sopa!",
                           "Colorea el dibujo a tu gusto."), 1):
        p.draw_circle((M + 20, y - 7), 19, color=(0, 0, 0), width=2)
        texto(p, M + 20, y, str(k), 21, "k")
        y = parrafo(p, M + 55, y, W - 2 * M - 60, s, 19) + 22
    caja(p, M, y - 8, W - M, y + 92)
    parrafo(p, M + 18, y + 20, W - 2 * M - 36,
            "¡Ojo! En la lista, algunas palabras llevan tilde (ÁRBOL). Dentro de la sopa, las letras van sin tilde (ARBOL). "
            "La Ñ sí es una letra aparte.", 16)
    y += 135
    texto(p, W / 2, y, "Los tres niveles", 25, "k")
    for k, s in enumerate(("Fácil: palabras hacia la derecha y hacia abajo", "Medio: también en diagonal hacia abajo",
                           "Difícil: también en diagonal hacia arriba")):
        y += 42
        for j in range(3):
            estrella(p, M + 14 + j * 24, y - 6, 11, j <= k)
        texto(p, M + 90, y, s, 17, "b", "l")

    # sopas
    sols = []
    for i, (titulo, palabras, adivina, resp, _) in enumerate(TEMAS, 1):
        nivel = (i - 1) // 20
        lista = palabras.split()
        limpias = [llano(w) for w in lista] + [llano(resp)]
        assert len(lista) == (6, 8, 10)[nivel] and len(set(limpias)) == len(limpias), titulo
        assert not any(a != b and (a in b or a[::-1] in b) for a in limpias for b in limpias), (titulo, limpias)
        g, pos = sopa(limpias, nivel, i)
        sols.append((titulo, resp, g, pos))
        p = nueva()
        for j in range(3):
            estrella(p, M + 12 + j * 22, 48, 10, j <= nivel)
        texto(p, W - M, 54, f"{i}", 20, "k", "r")
        t = 32
        while F["k"].text_length(titulo, t) > W - 2 * M - 160:
            t -= 1
        texto(p, W / 2, 58, titulo, t, "k")
        cell = NIVELES[nivel]["cell"]
        lado = cell * len(g)
        x0, y0 = (W - lado) / 2, 80 + (396 - lado) / 2
        caja(p, x0 - 8, y0 - 8, x0 + lado + 8, y0 + lado + 8, .03, 2.4)
        cuadricula(p, g, x0, y0, cell, (28, 25, 22)[nivel])
        # lista de palabras (izquierda), dibujo (derecha), adivinanza (abajo a la izquierda)
        filas = (len(lista) + 1) // 2
        for k, w in enumerate(lista):
            x, yy = M + (k // filas) * 146, 514 + (k % filas) * (30, 27, 23)[nivel]
            caja(p, x, yy - 12, x + 13, yy + 1, .15, 1.3)
            texto(p, x + 20, yy, w, 16 if len(w) < 11 else 14.5, "b", "l")
        caja(p, M, 632, 352, 748, .08)
        yy = parrafo(p, M + 12, 655, 352 - M - 24, adivina, 16, alto=1.25)
        assert yy < 725, titulo
        hueco = min(26, (352 - M - 30) / len(resp))
        xx = (M + 352) / 2 - hueco * len(resp) / 2
        for k in range(len(resp)):
            p.draw_line((xx + hueco * k + 2, 736), (xx + hueco * (k + 1) - 2, 736), width=1.6)
        dibujo(p, i, 366, 502, W - M, 748)

    # soluciones, 6 por pagina
    for ini in range(0, len(sols), 6):
        p = nueva()
        texto(p, W / 2, 56, "Soluciones", 26, "k")
        for k, (titulo, resp, g, pos) in enumerate(sols[ini:ini + 6]):
            lado = 172
            cell = lado / len(g)
            x0, y0 = (W / 4 + 14, 3 * W / 4 - 14)[k % 2] - lado / 2, 100 + (k // 2) * 228
            texto(p, x0 + lado / 2, y0 - 9, f"{ini + k + 1}. {titulo}", 11.5)
            for w, cells in pos.items():
                (a, b), (c, e) = cells[0], cells[-1]
                p.draw_line((x0 + cell * (b + .5), y0 + cell * (a + .5)), (x0 + cell * (e + .5), y0 + cell * (c + .5)),
                            color=(.78,) * 3 if w != llano(resp) else (.55,) * 3, width=cell * .74, lineCap=1)
            cuadricula(p, g, x0, y0, cell, cell * .66)
            texto(p, x0 + lado / 2, y0 + lado + 14, f"Adivinanza: {resp}", 11)

    # diploma y despedida
    p = nueva()
    caja(p, M, M, W - M, H - M, .04, 5)
    caja(p, M + 10, M + 10, W - M - 10, H - M - 10, .04, 1.5)
    texto(p, W / 2, 150, "DIPLOMA", 58, "k")
    texto(p, W / 2, 195, "de súper buscador de palabras", 23)
    dibujo(p, 60, 200, 225, 412, 465)
    texto(p, W / 2, 510, "Para:", 20)
    p.draw_line((130, 560), (482, 560), width=1.5)
    texto(p, W / 2, 610, "por resolver las 60 sopas de letras", 20)
    texto(p, W / 2, 637, "y todas sus adivinanzas", 20)
    texto(p, W / 2, 695, "Fecha: ______________________", 16)
    p = nueva()
    texto(p, W / 2, 130, "¡Gracias por jugar!", 38, "k")
    dibujo(p, 55, 150, 170, 462, 470)
    parrafo(p, 90, 530, W - 180, "Mamá, papá: si a tu peque le gustó este libro, cuéntalo con una opinión en Amazon. "
            "Tu comentario sincero ayuda a otras familias a encontrarlo.", 18, "b", 1.4, "c")

    if doc.page_count % 2:
        nueva()
    os.makedirs(OUT, exist_ok=True)
    doc.subset_fonts()
    doc.set_metadata({"title": "Sopa de letras para niños de 6 a 8 años", "author": AUTOR})
    doc.save(os.path.join(OUT, "libro_es.pdf"), garbage=4, deflate=True)
    print("ok", doc.page_count, "paginas")


def portada():
    import pymupdf
    from PIL import Image

    dibujar.HERE, dibujar.IN, dibujar.OUT = HERE, IN, OUT
    import portada as p  # despues de cambiar las rutas: las copia al importarse
    doc = pymupdf.open(os.path.join(OUT, "libro_es.pdf"))
    p.PAGES = doc.page_count  # el lomo depende de las paginas
    p.SPINE = p.PAGES * 0.002252
    p.W = round((2 * p.TRIM_W + p.SPINE + 2 * p.BLEED) * p.DPI)
    p.FRONT_X = p.px(p.BLEED + p.TRIM_W + p.SPINE)

    def muestra(i):  # en la contraportada van paginas reales del libro, centradas en un cuadrado
        pix = doc[{1: 2, 22: 26, 37: 45}[i]].get_pixmap(dpi=100, colorspace=pymupdf.csGRAY)
        pag = Image.frombytes("L", (pix.width, pix.height), pix.samples)
        q = Image.new("L", (pix.height,) * 2, 255)
        q.paste(pag, ((pix.height - pix.width) // 2, 0))
        b = io.BytesIO()
        q.save(b, "PNG")
        return b

    p.find = muestra
    p.TEXT = {"es": dict(top="Sopa de", big="LETRAS", bottom="para Niños de 6 a 8 Años",
                         sub="60 sopas  •  adivinanzas  •  dibujos para colorear",
                         back=["¡Busca, adivina y colorea!", "",
                               "• 60 sopas de letras en español, con letra grande",
                               "• 3 niveles: fácil, medio y difícil",
                               "• Una adivinanza escondida en cada sopa",
                               "• Un dibujo para colorear en cada página",
                               "• Soluciones y diploma al final"])}
    p.build()


if __name__ == "__main__":
    prueba = list(lineas([list("SOL"), list("XOX"), list("XXL")]))  # el verificador ve las 8 direcciones
    assert len(prueba) == 32 and len(apariciones(prueba, "SOL")) == 2 and apariciones(prueba, "LOX")
    assert len(TEMAS) == 60 and len({t[3] for t in TEMAS}) == 60
    {"generar": generar, "armar": armar, "portada": portada}[sys.argv[1]]()
