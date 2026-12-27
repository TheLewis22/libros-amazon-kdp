"""Libro para colorear de unicornios, sirenas y princesas. Reutiliza el armador de ../libro-dinosaurios/dibujar.py

  python libro.py generar   -> crea con Codex (ChatGPT Plus) los dibujos que falten en dibujos/
  python libro.py armar     -> salida/libro_es.pdf y salida/libro_en.pdf
  python libro.py portada   -> salida/portada_es.pdf y salida/portada_en.pdf (usa portada.png)
Para repetir un dibujo, borralo y vuelve a ejecutar "generar".
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "libro-dinosaurios"))
import dibujar

LISTA = [  # (espanol, ingles, que dibujar)
    ("Unicornio", "Unicorn", "a cute smiling unicorn standing, with a flowing mane and a spiral horn"),
    ("Sirena", "Mermaid", "a cute smiling little mermaid girl sitting on a rock, with long hair, a seashell top and a fish tail"),
    ("Princesa", "Princess", "a cute smiling little princess girl in a simple puffy gown and a small crown"),
    ("Unicornio en el Arcoíris", "Rainbow Unicorn", "a cute smiling unicorn jumping over a simple rainbow with two clouds"),
    ("Sirena y Pececito", "Mermaid and Fish", "a cute smiling little mermaid girl swimming next to a smiling little fish, with bubbles"),
    ("Castillo", "Castle", "a simple fairytale castle with three round towers, pointed roofs and small flags"),
    ("Unicornio Bebé", "Baby Unicorn", "a cute smiling baby unicorn lying down on grass with a few flowers"),
    ("Princesa con Corona", "Princess with Crown", "a cute smiling little princess girl holding a big crown with both hands"),
    ("Caballito de Mar", "Seahorse", "a cute smiling seahorse with a tiny crown, and bubbles"),
    ("Unicornio Volador", "Flying Unicorn", "a cute smiling unicorn with small feathered wings flying among stars"),
    ("Sirena con Concha", "Mermaid with Shell", "a cute smiling little mermaid girl holding a big scallop shell with a pearl"),
    ("Princesa y su Gatito", "Princess and Kitten", "a cute smiling little princess girl hugging a smiling kitten"),
    ("Unicornio con Flores", "Unicorn with Flowers", "a cute smiling unicorn with a flower crown on its head"),
    ("Tortuga Marina", "Sea Turtle", "a cute smiling sea turtle swimming with bubbles"),
    ("Hada", "Fairy", "a cute smiling little fairy girl with butterfly wings holding a star wand"),
    ("Unicornio y Luna", "Unicorn and Moon", "a cute smiling unicorn sleeping on a crescent moon with stars"),
    ("Sirena en la Ola", "Mermaid on a Wave", "a cute smiling little mermaid girl jumping out of one big simple wave"),
    ("Princesa Bailando", "Dancing Princess", "a cute smiling little princess girl twirling in a wide gown"),
    ("Pulpo", "Octopus", "a cute smiling octopus with a little bow on its head"),
    ("Unicornio con Globos", "Unicorn with Balloons", "a cute smiling unicorn holding three balloons"),
    ("Delfín", "Dolphin", "a cute smiling dolphin jumping over one simple wave"),
    ("Princesa en el Carruaje", "Princess Carriage", "a pumpkin-shaped fairytale carriage with round wheels and a smiling little princess girl waving from the window"),
    ("Sirena Durmiendo", "Sleeping Mermaid", "a cute little mermaid girl sleeping inside a big open clam shell"),
    ("Unicornio y Pastel", "Unicorn Birthday Cake", "a cute smiling unicorn next to a big birthday cake with candles"),
    ("Corona", "Crown", "a big simple princess crown with round jewels"),
    ("Estrella de Mar", "Starfish", "a cute smiling starfish on sand with a small shell"),
    ("Princesa y el Dragón", "Princess and Dragon", "a cute smiling little princess girl and a friendly smiling baby dragon side by side"),
    ("Unicornio Corriendo", "Running Unicorn", "a cute smiling unicorn galloping, with hearts"),
    ("Ballena", "Whale", "a cute smiling whale spouting water"),
    ("Varita Mágica", "Magic Wand", "a magic wand with a big star on top and little sparkles"),
    ("Sirena y Tesoro", "Mermaid Treasure", "a cute smiling little mermaid girl next to a small open treasure chest with pearls"),
    ("Princesa en el Columpio", "Princess on a Swing", "a cute smiling little princess girl on a swing hanging from a tree branch with flowers"),
    ("Unicornio y Mariposas", "Unicorn and Butterflies", "a cute smiling unicorn looking at two butterflies"),
    ("Medusa", "Jellyfish", "a cute smiling jellyfish with wavy tentacles"),
    ("Zapatilla de Cristal", "Glass Slipper", "a single elegant high-heeled slipper with a bow, on a small cushion"),
    ("Unicornio Bailarín", "Ballerina Unicorn", "a cute smiling unicorn standing on its hind legs wearing a tutu"),
    ("Sirena y Tortuga", "Mermaid and Turtle", "a cute smiling little mermaid girl riding a smiling sea turtle"),
    ("Princesa Leyendo", "Princess Reading", "a cute smiling little princess girl sitting and reading a book"),
    ("Pez Payaso", "Clownfish", "a cute smiling striped clownfish with sea anemone"),
    ("Unicornio Arcoíris y Nubes", "Unicorn in the Clouds", "a cute smiling unicorn standing on fluffy clouds with a sun"),
]
PEDIDO = ("Use your built-in image generation tool exactly once (do not draw with code, do not use an API key). Prompt: "
          + dibujar.PROMPT + ". The whole subject must fit inside the image with a wide empty white margin on every "
          "side, nothing cropped. Correct simple anatomy (normal number of legs, arms, fingers and eyes), an original design not resembling any known movie or TV character, no stray shapes, no letters, no numbers, "
          "no logos. Save the result as dibujos/{:02d}.png in the current directory. "
          "If image generation is unavailable or a usage limit is reached, say so and stop.")

dibujar.HERE = HERE
dibujar.IN, dibujar.OUT = os.path.join(HERE, "dibujos"), os.path.join(HERE, "salida")
dibujar.DINOS = LISTA
import portada  # despues de cambiar las rutas: las copia al importarse

portada.SKY, portada.SKY2 = (255, 150, 205), (200, 140, 255)  # rayos rosas y lilas, como las portadas que mas venden
portada.GRASS = (255, 255, 255)  # nube blanca en vez de pasto

portada.TEXT = {
    "es": dict(top="Mi Gran Libro de", big="UNICORNIOS", bottom="Sirenas y Princesas",
               sub="40 dibujos grandes y fáciles  •  4 a 8 años",
               back=["¡Un mundo mágico para colorear!", "",
                     "• 40 unicornios, sirenas y princesas",
                     "• Líneas gruesas y dibujos sencillos",
                     "• Una sola cara impresa, reverso en blanco",
                     "• El nombre de cada dibujo para aprender jugando"]),
    "en": dict(top="My Big Book of", big="UNICORNS", bottom="Mermaids & Princesses",
               sub="40 big & easy pages  •  Ages 4-8",
               back=["A magical world to color!", "",
                     "• 40 unicorns, mermaids and princesses",
                     "• Thick lines and simple designs",
                     "• Single-sided pages with blank backs",
                     "• Each picture's name to learn while playing"]),
}


def generar():
    fallos = 0
    for i, (_, _, que) in enumerate(LISTA, 1):
        if dibujar.find(i):
            continue
        r = subprocess.run(["codex.cmd", "exec", "--skip-git-repo-check", "--sandbox", "workspace-write", "-"],
                           input=PEDIDO.format(que, i), cwd=HERE, capture_output=True, encoding="utf-8", errors="replace")
        ok = bool(dibujar.find(i))
        print(f"{i:02d}", "ok" if ok else "FALLO: " + (r.stdout + r.stderr)[-600:], flush=True)
        fallos = 0 if ok else fallos + 1
        if fallos == 2:  # probablemente se acabo el limite del plan: no insistir
            sys.exit("Detenido tras 2 fallos seguidos")


if __name__ == "__main__":
    assert len(LISTA) == 40 and len({v[1] for v in LISTA}) == 40
    {"generar": generar, "armar": dibujar.build, "portada": portada.build}[sys.argv[1]]()
