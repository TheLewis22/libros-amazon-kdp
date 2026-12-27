"""Genera los 40 dibujos con la API de OpenAI y los guarda en dibujos/01.png ... 40.png.

Requisitos (una sola vez):
  pip install openai
  y la clave en la variable OPENAI_API_KEY (nunca la escribas en este archivo).
Uso:
  python generar.py
Si se corta, vuelve a ejecutarlo: salta los dibujos que ya existen (no pagas dos veces).
"""
import base64, os, sys
from openai import OpenAI
from dibujar import DINOS, PROMPT, IN, find

MODEL = os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1")  # cambia el modelo sin tocar el codigo

if not os.environ.get("OPENAI_API_KEY"):
    sys.exit("Falta la clave: configura la variable OPENAI_API_KEY y abre una terminal nueva.")

client = OpenAI()
os.makedirs(IN, exist_ok=True)
for i, (_, _, what) in enumerate(DINOS, 1):
    if find(i):
        continue
    print(f"Generando {i:02d}/{len(DINOS)}: {what}")
    r = client.images.generate(model=MODEL, prompt=PROMPT.format(what), size="1024x1024")
    with open(os.path.join(IN, f"{i:02d}.png"), "wb") as f:
        f.write(base64.b64decode(r.data[0].b64_json))
print("Listo. Ahora ejecuta: python dibujar.py")
