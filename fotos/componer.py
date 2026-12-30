"""python3 componer.py <recortes> <decants>: junta frasco y decant en public/assets/productos/<id>.webp (fondo transparente)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
RECORTES, DECANTS = map(Path, sys.argv[1:3])
L, SUELO = 1000, 930


def limpiar(im, corte):
    a = np.array(im.convert("RGBA")).astype("float32")
    a[..., 3] = ((a[..., 3] - corte) * 255 / 110).clip(0, 255)
    im = Image.fromarray(a.astype("uint8"))
    return im.crop(im.getchannel("A").point(lambda v: 255 * (v > 90)).getbbox())


def sombra(lienzo, x, ancho):
    capa = Image.new("L", (L, L), 0)
    y, x0, x1 = np.mgrid[0:L, 0:L][0], x, x + ancho
    xs = np.mgrid[0:L, 0:L][1]
    cx, rx = (x0 + x1) / 2, ancho * .56
    for ry, fuerza in ((26, 70), (9, 120)):
        d = ((xs - cx) / rx) ** 2 + ((y - SUELO + 3) / ry) ** 2
        capa = Image.fromarray(np.maximum(np.array(capa), (fuerza * (1 - d).clip(0, 1) ** .7)).astype("uint8"))
    capa = capa.filter(ImageFilter.GaussianBlur(5))
    s = Image.new("RGBA", (L, L), (12, 20, 16, 0))
    s.putalpha(capa)
    lienzo.alpha_composite(s)


for p in json.loads((RAIZ / "data/productos.json").read_text(encoding="utf-8")):
    k = p["id"]
    frasco = limpiar(Image.open(RECORTES / f"{k}.png"), 150 if k == "kenzo-homme-edt-intense" else 40)
    decant = Image.open(DECANTS / f"{k}.png").convert("RGBA")
    decant = decant.resize((round(decant.width * 640 / decant.height), 640), Image.LANCZOS)
    e = min(850 / frasco.height, 640 / frasco.width)
    frasco = frasco.resize((round(frasco.width * e), round(frasco.height * e)), Image.LANCZOS)
    hueco = 26
    x = (L - frasco.width - hueco - decant.width) // 2
    xd = x + frasco.width + hueco
    lienzo = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    sombra(lienzo, x, frasco.width)
    sombra(lienzo, xd, decant.width)
    lienzo.alpha_composite(frasco, (x, SUELO - frasco.height))
    lienzo.alpha_composite(decant, (xd, SUELO - decant.height))
    lienzo.save(RAIZ / f"public/assets/productos/{k}.webp", quality=84, method=4)
