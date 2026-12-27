"""Arma el libro para colorear a partir de dibujos hechos con IA.

1. Genera cada dibujo con el prompt de prompts.txt y guardalo en la carpeta dibujos/ como 01.png, 02.png ... 40.png
   (tambien vale .jpg o .webp).
2. Ejecuta:  python dibujar.py
   -> salida/libro_es.pdf y salida/libro_en.pdf (8.5x11 in, 300 DPI, reverso en blanco)
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IN, OUT = os.path.join(HERE, "dibujos"), os.path.join(HERE, "salida")
DPI = 300
PAGE = (int(8.5 * DPI), int(11 * DPI))   # 2550 x 3300, sin sangrado
ART = (2100, 2250)                        # caja del dibujo; margenes >= 0.75 in
ART_TOP = 330
FONT = "C:/Windows/Fonts/arialbd.ttf"

DINOS = [  # (espanol, ingles, que dibujar)
    ("Tiranosaurio Rex", "T-Rex", "a T-Rex"),
    ("Triceratops", "Triceratops", "a Triceratops"),
    ("Estegosaurio", "Stegosaurus", "a Stegosaurus"),
    ("Braquiosaurio", "Brachiosaurus", "a Brachiosaurus"),
    ("Velocirraptor", "Velociraptor", "a Velociraptor"),
    ("Anquilosaurio", "Ankylosaurus", "an Ankylosaurus"),
    ("Pterodáctilo", "Pterodactyl", "a Pterodactyl flying"),
    ("Espinosaurio", "Spinosaurus", "a Spinosaurus"),
    ("Parasaurolofus", "Parasaurolophus", "a Parasaurolophus"),
    ("Diplodocus", "Diplodocus", "a Diplodocus"),
    ("Paquicefalosaurio", "Pachycephalosaurus", "a Pachycephalosaurus"),
    ("Plesiosaurio", "Plesiosaurus", "a Plesiosaurus swimming"),
    ("Alosaurio", "Allosaurus", "an Allosaurus"),
    ("Iguanodonte", "Iguanodon", "an Iguanodon"),
    ("Dilofosaurio", "Dilophosaurus", "a Dilophosaurus"),
    ("Apatosaurio", "Apatosaurus", "an Apatosaurus"),
    ("Carnotauro", "Carnotaurus", "a Carnotaurus"),
    ("Mosasaurio", "Mosasaurus", "a Mosasaurus swimming"),
    ("Estiracosaurio", "Styracosaurus", "a Styracosaurus"),
    ("Gallimimus", "Gallimimus", "a Gallimimus running"),
    ("¡Hola, bebé T-Rex!", "Hello, Baby T-Rex!", "a baby T-Rex hatching from an egg"),
    ("¡A jugar!", "Let's Play!", "a Triceratops playing with a ball"),
    ("Día de playa", "Beach Day", "a dinosaur at the beach with a sand bucket"),
    ("¡Globos!", "Balloons!", "a dinosaur holding balloons"),
    ("Mamá y bebé", "Mom and Baby", "a mom and baby Brachiosaurus"),
    ("¡Qué rico!", "Yummy!", "a dinosaur eating leaves from a tree"),
    ("El nido", "The Nest", "dinosaur eggs in a nest"),
    ("El volcán", "The Volcano", "a dinosaur next to a small volcano"),
    ("¡Qué sombrero!", "Nice Hat!", "a Stegosaurus wearing a hat"),
    ("Buenas noches", "Good Night", "a dinosaur sleeping"),
    ("¡Feliz cumpleaños!", "Happy Birthday!", "a dinosaur with a birthday cake"),
    ("Sobre las nubes", "Above the Clouds", "a Pterodactyl flying over clouds"),
    ("Hora de leer", "Reading Time", "a dinosaur reading a book"),
    ("¡En patineta!", "Skateboarding!", "a dinosaur riding a skateboard"),
    ("Huellas", "Footprints", "dinosaur footprints and a bone"),
    ("Flores", "Flowers", "an Ankylosaurus with flowers"),
    ("Dino astronauta", "Astronaut Dino", "a dinosaur astronaut in space"),
    ("Mejores amigos", "Best Friends", "two dinosaur friends hugging"),
    ("A pescar", "Gone Fishing", "a dinosaur fishing"),
    ("El fósil", "The Fossil", "a dinosaur skeleton fossil"),
]

PROMPT = ("Children's coloring book page of {}, cute friendly cartoon style, very thick clean black outlines, "
          "pure white background, no shading, no gray, no color, no text, large simple shapes, centered, "
          "minimal details, for kids ages 3-5, square image")


def write_prompts():
    with open(os.path.join(HERE, "prompts.txt"), "w", encoding="utf-8") as f:
        for i, (_, _, what) in enumerate(DINOS, 1):
            f.write(f"{i:02d}.png\n{PROMPT.format(what)}\n\n")


def find(i):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = os.path.join(IN, f"{i:02d}.{ext}")
        if os.path.exists(p):
            return p


def clean(path):
    """Pasa a blanco y negro puro (sin grises), recorta el borde vacio y ajusta a la caja."""
    g = Image.open(path).convert("L").point(lambda v: 255 if v > 150 else 0)
    box = Image.eval(g, lambda v: 255 - v).getbbox()
    assert box, f"{path} esta en blanco"
    g = g.crop(box)
    s = min(ART[0] / g.width, ART[1] / g.height)  # agranda o achica hasta llenar la caja
    g = g.resize((round(g.width * s), round(g.height * s)), Image.LANCZOS)
    return g.point(lambda v: 255 if v > 128 else 0)


def page(art, name):
    img = Image.new("L", PAGE, 255)
    img.paste(art, ((PAGE[0] - art.width) // 2, ART_TOP + (ART[1] - art.height) // 2))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 170)
    w = d.textlength(name, font=f)
    # letras huecas: tambien se colorean
    d.text(((PAGE[0] - w) / 2, 2720), name, font=f, fill=255, stroke_width=9, stroke_fill=0)
    return img


def build():
    write_prompts()
    os.makedirs(OUT, exist_ok=True)
    found = [(i, find(i)) for i in range(1, len(DINOS) + 1)]
    missing = [f"{i:02d}" for i, p in found if not p]
    if missing:
        print("Faltan dibujos:", ", ".join(missing))
    arts = {i: clean(p) for i, p in found if p}
    if not arts:
        return
    blank = Image.new("L", PAGE, 255)
    for lang, idx in (("es", 0), ("en", 1)):
        pages = []
        for i, art in arts.items():
            pages += [page(art, DINOS[i - 1][idx]), blank]  # reverso en blanco: el color no traspasa
        pdf = os.path.join(OUT, f"libro_{lang}.pdf")
        pages[0].save(pdf, save_all=True, append_images=pages[1:], resolution=DPI)
        pages[0].save(os.path.join(OUT, f"vista_{lang}.png"))
        print("ok", pdf, len(pages), "paginas")


if __name__ == "__main__":
    build()
