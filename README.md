# Libros para Amazon KDP y packs en PDF

Arma libros listos para subir a Amazon KDP (interior y portada con medidas exactas) y packs de fichas en PDF para vender. Los dibujos se generan con IA y el resto lo hace Python.

| Carpeta | Qué hace |
|---|---|
| `libro-dinosaurios` | Libro para colorear en español e inglés. **Es la base: los demás usan su `dibujar.py` y su `portada.py`** |
| `libro-vehiculos`, `libro-unicornios` | Los mismos pasos con otros temas |
| `libro-sopa-ninos` | 60 sopas de letras con 3 niveles, adivinanzas, soluciones y diploma |
| `packs-pdf` | Dos packs en A4: dibujos para colorear y 40 fichas de inicial |
| `textos-para-redes.md` | Publicaciones para compartir los libros |

Cada libro trae su `ficha-del-libro.md` con título, descripción, palabras clave y categorías. La guía para subirlo está en [guia-kdp.md](libro-dinosaurios/guia-kdp.md).

## Qué hace falta

- Windows (usa las letras Arial, Arial Black y Comic Sans de `C:/Windows/Fonts`).
- Python 3.12 o más nuevo y `pip install -r requirements.txt`.
- Para generar los dibujos, una de estas dos: [Codex](https://developers.openai.com/codex/cli) con una cuenta de ChatGPT, o la API de OpenAI con la clave en la variable `OPENAI_API_KEY`. La clave nunca se escribe en los archivos.

## Hacer un libro

```bash
cd libro-vehiculos
python libro.py generar    # dibujos que falten, en dibujos/01.png, 02.png...
python libro.py armar      # interior: salida/libro_es.pdf y libro_en.pdf
python libro.py portada    # portada con lomo; antes hay que poner portada.png (con fondo transparente)
```

En `libro-dinosaurios` los pasos son `python generar.py`, `python dibujar.py` y `python portada.py`.

El nombre del autor en la sopa de letras y los packs se pone con la variable `AUTOR`. Las carpetas tienen que quedarse juntas porque comparten código.

`packs-pdf/packs.py` usa los dibujos de los tres libros para colorear, así que va al final.

## Antes de publicar

- Revisa cada dibujo: la IA a veces deja patas de más, letras o partes cortadas. Para repetir uno, bórralo y vuelve a ejecutar `generar`.
- Si cambia el número de páginas, cambia el lomo de la portada (`PAGES` en `portada.py`).
- KDP pide declarar el contenido hecho con IA.

Los dibujos y los PDF terminados no están en este repositorio.
