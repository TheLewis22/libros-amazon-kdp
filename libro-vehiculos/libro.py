"""Libro para colorear de vehiculos. Reutiliza el armador de ../libro-dinosaurios/dibujar.py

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

VEHICULOS = [  # (espanol, ingles, que dibujar)
    ("Camión Volquete", "Dump Truck", "a smiling dump truck"),
    ("Camión de Bomberos", "Fire Truck", "a smiling fire truck with a ladder on top"),
    ("Tractor", "Tractor", "a smiling farm tractor with big rear wheels"),
    ("Excavadora", "Excavator", "a smiling excavator with its digging arm and bucket raised"),
    ("Tren", "Train", "a little steam locomotive seen exactly from the side, with big friendly eyes and a smile on the side wall of its driver cab (the front of the boiler is plain, with no face), and a puff of smoke"),
    ("Avión", "Airplane", "a smiling passenger airplane flying above one cloud"),
    ("Helicóptero", "Helicopter", "a smiling helicopter in the air"),
    ("Ambulancia", "Ambulance", "a smiling ambulance with a siren on the roof and a heart on its side"),
    ("Auto de Policía", "Police Car", "a smiling police car with roof lights and a star on the door"),
    ("Autobús Escolar", "School Bus", "a smiling school bus"),
    ("Cohete", "Rocket", "a smiling space rocket flying, with two stars"),
    ("Barco", "Boat", "a smiling tugboat on simple waves"),
    ("Submarino", "Submarine", "a smiling submarine underwater with a periscope and bubbles"),
    ("Auto de Carreras", "Race Car", "a smiling race car with a rear spoiler"),
    ("Camión Monstruo", "Monster Truck", "a smiling monster truck with giant wheels"),
    ("Hormigonera", "Cement Mixer", "a smiling cement mixer truck with a big round drum"),
    ("Bulldozer", "Bulldozer", "a smiling bulldozer with a wide front blade"),
    ("Grúa", "Crane Truck", "a smiling mobile crane truck with a hook hanging from its boom"),
    ("Camión de Basura", "Garbage Truck", "a smiling garbage truck"),
    ("Camión de Helados", "Ice Cream Truck", "a smiling ice cream truck with a giant ice cream cone on the roof"),
    ("Motocicleta", "Motorcycle", "a smiling motorcycle, side view"),
    ("Bicicleta", "Bicycle", "a simple bicycle with a front basket, side view, exactly two wheels"),
    ("Globo Aerostático", "Hot Air Balloon", "a smiling hot air balloon with a basket and one cloud"),
    ("Velero", "Sailboat", "a smiling sailboat with two sails on simple waves"),
    ("Taxi", "Taxi", "a smiling taxi car with a blank sign on the roof"),
    ("Camioneta", "Pickup Truck", "a smiling pickup truck carrying pumpkins"),
    ("Scooter", "Scooter", "a smiling motor scooter, side view"),
    ("Tranvía", "Tram", "a smiling city tram"),
    ("Tren Bala", "Bullet Train", "a smiling bullet train with a long rounded nose"),
    ("Camión Remolque", "Tow Truck", "a smiling tow truck with a hook at the back"),
    ("Casa Rodante", "Camper Van", "a smiling camper van with a pop-up roof and curtains"),
    ("Cuatrimoto", "Quad Bike", "a smiling quad bike with four chunky tires"),
    ("Nave Espacial", "Spaceship", "a smiling round flying saucer spaceship with a dome and two stars"),
    ("Rover Lunar", "Moon Rover", "a smiling moon rover with six wheels and a small antenna on the moon"),
    ("Cosechadora", "Harvester", "a smiling combine harvester with a wide front reel"),
    ("Montacargas", "Forklift", "a smiling forklift carrying one wooden box"),
    ("Barco Pirata", "Pirate Ship", "a smiling pirate ship with one big sail and a flag on simple waves"),
    ("Avioneta", "Biplane", "a smiling old-fashioned biplane with a front propeller"),
    ("Camión de Carga", "Big Rig", "a smiling semi truck pulling a long trailer"),
    ("Quitanieves", "Snow Plow", "a smiling snow plow truck with a front blade and snowflakes"),
]
PEDIDO = ("Use your built-in image generation tool exactly once (do not draw with code, do not use an API key). Prompt: "
          + dibujar.PROMPT + ". The whole vehicle must fit inside the image with a wide empty white margin on every "
          "side, nothing cropped. Correct simple anatomy of the vehicle, no stray shapes, no letters, no numbers, "
          "no logos. Save the result as dibujos/{:02d}.png in the current directory. "
          "If image generation is unavailable or a usage limit is reached, say so and stop.")

dibujar.HERE = HERE
dibujar.IN, dibujar.OUT = os.path.join(HERE, "dibujos"), os.path.join(HERE, "salida")
dibujar.DINOS = VEHICULOS
import portada  # despues de cambiar las rutas: las copia al importarse

# portada.png ya trae fondo transparente: se usa esa transparencia en vez de recortar el blanco
portada.cutout = lambda a: portada.Image.open(os.path.join(HERE, "portada.png")).getchannel("A").resize(a.size)
portada.SKY, portada.SKY2 = (255, 205, 30), (255, 165, 20)  # rayos amarillos y naranjas

portada.TEXT = {
    "es": dict(top="Mi Gran Libro de", big="VEHÍCULOS", bottom="para Colorear",
               sub="40 dibujos grandes y fáciles  •  3 a 5 años",
               back=["¡Arranca y colorea!", "",
                     "• 40 vehículos grandes y simpáticos",
                     "• Líneas gruesas para manos pequeñas",
                     "• Una sola cara impresa, reverso en blanco",
                     "• El nombre de cada vehículo para aprender jugando"]),
    "en": dict(top="My Big", big="VEHICLES", bottom="Coloring Book",
               sub="40 big & easy pages  •  Ages 3-5",
               back=["Start your crayons!", "",
                     "• 40 big, friendly vehicles",
                     "• Thick lines for little hands",
                     "• Single-sided pages with blank backs",
                     "• Each vehicle's name to learn while playing"]),
}


def generar():
    fallos = 0
    for i, (_, _, que) in enumerate(VEHICULOS, 1):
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
    assert len(VEHICULOS) == 40 and len({v[1] for v in VEHICULOS}) == 40
    {"generar": generar, "armar": dibujar.build, "portada": portada.build}[sys.argv[1]]()
