# Guía para subir el libro a Amazon KDP

Haz primero el libro en **inglés**; el de español es igual (paso 5).
Archivos: carpeta `libro-dinosaurios/salida`. Textos: `ficha-del-libro.md`.

## Paso 0: Cuenta (una sola vez)
1. Entra a **kdp.amazon.com** e inicia sesión con tu cuenta de Amazon.
2. Completa tus **datos de autor**, la **información fiscal** y tu **cuenta bancaria**. Esto lo haces tú.

## Paso 1: Crear el libro
Bookshelf → **+ Create** → **Paperback**.

## Paso 2: Paperback Details
| Campo | Qué poner |
|---|---|
| Language | English |
| Book Title | My Big Dinosaur Coloring Book |
| Subtitle | 40 Big & Easy Dinosaurs for Kids Ages 3–5, With Each Dino's Name |
| Author | Tu nombre o un seudónimo |
| Description | La descripción en inglés de la ficha |
| Publishing Rights | I own the copyright… |
| Keywords | Las 7 palabras clave de la ficha, una por casilla |
| Categories | Children's Coloring Books / Dinosaurs |
| Reading age | Mínimo 3, máximo 5 |

→ **Save and Continue**

## Paso 3: Paperback Content
| Opción | Qué elegir |
|---|---|
| ISBN | Get a free KDP ISBN |
| Ink and Paper | Black & white interior, white paper |
| Trim Size | 8.5 x 11 in |
| Bleed | **No Bleed** |
| Cover finish | Glossy |
| Manuscript | `salida/libro_en.pdf` |
| Book Cover | Upload a cover you already have → `salida/portada_en.pdf` |
| AI-generated content | **Yes**: imágenes con ChatGPT, textos con Claude |

**Launch Previewer** y revisa:
- Sin errores en rojo
- Título y T-Rex sin cortar
- **80 páginas** (si sale otro número, la portada no encaja: cambia `PAGES` en `portada.py`)

→ **Save and Continue**

## Paso 4: Rights & Pricing
- Territories: **All territories**
- Primary marketplace: **Amazon.com**
- Price: **$7.99 USD**
- Opcional: pide una **copia de prueba** antes de publicar

→ **Publish Your Paperback Book** (Amazon lo revisa en hasta 72 horas)

## Paso 5: Versión en español
Repite todo con:
- Language: **Spanish**
- Título, subtítulo, descripción y palabras clave en **español** (de la ficha)
- `libro_es.pdf` y `portada_es.pdf`
- Otro **ISBN gratis**
