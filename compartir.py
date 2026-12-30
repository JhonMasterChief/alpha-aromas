"""Imágenes de 1200x630 que se ven al pegar un enlace en WhatsApp o redes: foto, nombre y precio.
El nombre del archivo cambia si cambian la foto, los datos o este diseño, para que WhatsApp no
muestre un precio viejo. Las llama construir.py."""
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent
PUBLICO = RAIZ / "public"
SALIDA = PUBLICO / "assets/compartir"
FUENTES = PUBLICO / "assets/fuentes"
W, H = 1200, 630
COLORES = {  # fondo, acento, texto, suave, luz y sombra de la vitrina: los mismos de estilo.css
    "": ("#14281f", "#e2c98b", "#f1ebdd", "#b9c7ba", "#dfe8d8", "#a9bfa9"),
    "Damas": ("#301421", "#f3cdbd", "#f1ebdd", "#d9bcc4", "#fbe9e4", "#dfaeae"),
    "Caballeros": ("#19222d", "#d2e2ef", "#f1ebdd", "#b6c4d1", "#e6edf3", "#9fb4c7"),
}


def titulos(t):
    return ImageFont.truetype(FUENTES / "marcellus.woff2", t)


def texto(t, peso=400):
    f = ImageFont.truetype(FUENTES / "jost.woff2", t)
    f.set_variation_by_axes([peso])
    return f


def vitrina(w, h, luz, sombra):
    g = Image.radial_gradient("L").resize((int(w * 1.5), int(h * 1.5)), Image.BICUBIC)
    g = g.crop((int(w * .25), int(h * .3), int(w * .25) + w, int(h * .3) + h))
    return Image.composite(Image.new("RGB", (w, h), sombra), Image.new("RGB", (w, h), luz), g)


def recorte(foto, w, h):
    im = Image.open(PUBLICO / "assets/productos" / foto).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    k = min(w / im.width, h / im.height)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


def partir(d, frase, ancho, maximo, minimo, lineas):
    """El tamaño más grande con el que la frase cabe en ese número de líneas."""
    for t in range(maximo, minimo - 1, -2):
        f, filas = titulos(t), [""]
        for palabra in frase.split():
            prueba = f"{filas[-1]} {palabra}".strip()
            if d.textlength(prueba, f) <= ancho or not filas[-1]:
                filas[-1] = prueba
            else:
                filas.append(palabra)
        if len(filas) <= lineas and len(filas) * t * 1.1 <= 215 and all(d.textlength(x, f) <= ancho for x in filas):
            break
    return f, t, filas


def marca(d, x, y, acento, tinta):
    puntos = []
    curva = [((575, 55), (480, 300), (345, 440), (215, 440)), ((215, 440), (115, 440), (60, 350), (60, 248)),
             ((60, 248), (60, 145), (118, 58), (215, 58)), ((215, 58), (355, 58), (455, 250), (585, 440))]
    for a, b, c, z in curva:
        for i in range(25):
            t = i / 24
            puntos.append(tuple(x + .085 * ((1 - t) ** 3 * a[j] + 3 * (1 - t) ** 2 * t * b[j] + 3 * (1 - t) * t * t * c[j] + t ** 3 * z[j]) + (y if j else 0) - (x if j else 0) for j in (0, 1)))
    d.line(puntos, fill=acento, width=4, joint="curve")
    d.text((x + 68, y + 21), "Alpha Aromas", font=titulos(32), fill=tinta, anchor="lm")


def guardar(nombre, clave, dibujar):
    codigo = Path(__file__).read_bytes()
    h = hashlib.sha256(codigo + repr(clave).encode())
    ruta = SALIDA / f"{nombre}-{h.hexdigest()[:8]}.jpg"
    if not ruta.exists():
        SALIDA.mkdir(exist_ok=True)
        dibujar().save(ruta, "JPEG", quality=86, optimize=True, progressive=True)
    return ruta.relative_to(PUBLICO).as_posix()


def huella(p):
    return hashlib.sha256((PUBLICO / "assets/productos" / p["foto"]).read_bytes()).hexdigest()


def imagen_perfume(p, p5, p10):
    def dibujar():
        fondo, acento, tinta, suave, luz, sombra = COLORES.get(p["para"], COLORES[""])
        im = Image.new("RGB", (W, H), fondo)
        im.paste(vitrina(570, H, luz, sombra), (0, 0))
        f = recorte(p["foto"], 470, 530)
        im.paste(f, ((570 - f.width) // 2, H - 45 - f.height), f)
        d = ImageDraw.Draw(im)
        x = 625
        marca(d, x, 48, acento, tinta)
        f, t, filas = partir(d, p["nombre"], W - x - 45, 78, 40, 3)
        y = 165
        for fila in filas:
            d.text((x, y), fila, font=f, fill=tinta)
            y += round(t * 1.1)
        d.text((x, y + 14), p["casa"], font=texto(34), fill=suave)
        if p["pronto"]:
            d.text((x, 500), "Llegará pronto", font=texto(48, 500), fill=acento)
        else:
            for i, (ml, precio) in enumerate((("5 ml", p5), ("10 ml", p10))):
                cx = x + i * 255
                d.text((cx, 448), f"Decant {ml}", font=texto(30), fill=suave)
                d.text((cx, 484), precio, font=texto(76, 600), fill=acento)
        return im
    return guardar(p["id"], (p["nombre"], p["casa"], p["para"], p["pronto"], p5, p10, huella(p)), dibujar)


def imagen_tienda(tres, cantidad, desde):
    def dibujar():
        fondo, acento, tinta, suave, luz, sombra = COLORES[""]
        im = Image.new("RGB", (W, H), fondo)
        im.paste(vitrina(660, H, luz, sombra), (540, 0))
        for p, cx, alto in ((tres[0], 642, 280), (tres[2], 1108, 280), (tres[1], 876, 390)):
            f = recorte(p["foto"], 330, alto)
            im.paste(f, (cx - f.width // 2, H - 50 - f.height), f)
        d = ImageDraw.Draw(im)
        marca(d, 55, 48, acento, tinta)
        f, t, filas = partir(d, "Deja huella, sin hacer ruido.", 450, 74, 40, 3)
        for i, fila in enumerate(filas):
            d.text((55, 170 + i * round(t * 1.1)), fila, font=f, fill=tinta)
        d.text((55, 470), f"{cantidad} perfumes en decants", font=texto(34), fill=suave)
        d.text((55, 512), f"Desde {desde}", font=texto(52, 600), fill=acento)
        return im
    return guardar("tienda", ([(p["id"], huella(p)) for p in tres], cantidad, desde), dibujar)


def limpiar(vigentes):
    for f in SALIDA.glob("*.jpg"):
        if f.relative_to(PUBLICO).as_posix() not in vigentes:
            f.unlink()
