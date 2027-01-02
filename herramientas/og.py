#!/usr/bin/env python3
"""Genera la tarjeta de enlace (1200x630) que verán WhatsApp, Slack o LinkedIn al pegar una URL.

    python3 herramientas/og.py

Escribe img/og.png. No lo ejecuta el build: la imagen se commitea y viaja con el sitio.
Sólo se toca cuando cambia la marca o el pie.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
NEGRO, PAPEL, TINTA, GRIS, BORDE = "#1B2430", "#FBFAF5", "#B4471F", "#9A9689", "#38455A"
W, H = 1200, 630


def fuente(fichero, tam):
    return ImageFont.truetype(str(RAIZ / "static" / "fuente" / fichero), tam)


def espaciado(d, xy, texto, font, relleno, fill):
    """Inter no tiene tracking en PIL: se dibuja letra a letra."""
    x, y = xy
    for c in texto:
        d.text((x, y), c, font=font, fill=fill)
        x += d.textlength(c, font=font) + relleno


def main():
    img = Image.new("RGB", (W, H), NEGRO)
    d = ImageDraw.Draw(img)

    margen = 96
    d.rectangle([0, 0, W, 14], fill=TINTA)          # filete superior, como en la web
    d.text((margen, H // 2 - 190), "Sergio", font=fuente("garamond.ttf", 148), fill=PAPEL)
    d.text((margen - 10, H // 2 - 66), "Gracia", font=fuente("garamond.ttf", 148), fill=PAPEL)

    d.rectangle([margen, H // 2 + 96, W - margen, H // 2 + 101], fill=TINTA)
    espaciado(d, (margen, H // 2 + 126), "SOFTWARE · SISTEMAS DE IA EN PRODUCCIÓN",
              fuente("inter400.ttf", 25), 3.4, GRIS)

    d.text((margen, H - 96), "sgracia.es", font=fuente("inter400.ttf", 26), fill=GRIS)
    destino = RAIZ / "img" / "og.png"
    img.save(destino, optimize=True)
    print(destino, destino.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
