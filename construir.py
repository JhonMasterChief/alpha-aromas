#!/usr/bin/env python3
"""Genera public/index.html con los datos de data/. Uso: python3 construir.py"""
import json, re, sys
from html import escape as e
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
FOTOS = RAIZ / "public/assets/productos"
PARA = ("Damas", "Caballeros", "Unisex")


def leer(nombre):
    return json.loads((RAIZ / "data" / nombre).read_text(encoding="utf-8"))


def dinero(v):
    return f"${v:.0f}" if v == int(v) else f"${v:.2f}"


def validar(negocio, productos):
    if not re.fullmatch(r"\d{10,15}", negocio["whatsapp"]):
        sys.exit("whatsapp: solo números con código de país, por ejemplo 584121234567")
    vistos = set()
    for p in productos:
        if not re.fullmatch(r"[a-z0-9-]+", p["id"]) or p["id"] in vistos:
            sys.exit(f"id inválido o repetido: {p['id']}")
        vistos.add(p["id"])
        if p["para"] not in PARA:
            sys.exit(f"{p['id']}: 'para' debe ser Damas, Caballeros o Unisex")
        for campo in ("precio_5ml", "precio_10ml"):
            if not isinstance(p[campo], (int, float)) or p[campo] <= 0:
                sys.exit(f"{p['id']}: revisa {campo}")
        for foto in filter(None, (p["foto"], p.get("foto_real"))):
            if not (FOTOS / foto).is_file():
                sys.exit(f"{p['id']}: falta la foto {foto}")


def tarjeta(p, whatsapp):
    nombre = e(p["nombre"])
    notas = "".join(
        f"<div><dt>{e(k)}</dt><dd>{e(', '.join(v))}</dd></div>" for k, v in p["notas"].items())
    real = (f'<img src="assets/productos/{e(p["foto_real"])}" alt="Foto real del frasco de {nombre}" loading="lazy">'
            if p.get("foto_real") else "")
    detalle = f"<details><summary>Notas olfativas</summary><dl>{notas}</dl>{real}</details>" if notas or real else ""
    if p["pronto"]:
        compra = (f'<p class="pronto">Llegará pronto</p>'
                  f'<a class="agregar" href="https://wa.me/{whatsapp}" data-aviso target="_blank" rel="noopener">Avísame</a>')
    else:
        tallas = "".join(
            f'<label><input type="radio" name="t-{p["id"]}" value="{ml}" data-precio="{p[f"precio_{ml}ml"]}"{" checked" if ml == 5 else ""}>'
            f'<span>{ml} ml <b>{dinero(p[f"precio_{ml}ml"])}</b></span></label>' for ml in (5, 10))
        compra = (f'<fieldset><legend class="oculto">Tamaño de {nombre}</legend>{tallas}</fieldset>'
                  f'<button class="agregar" type="button" aria-label="Agregar {nombre} al pedido">Agregar</button>')
    buscar = e(" ".join([p["nombre"], p["casa"], p["tipo"], *(n for v in p["notas"].values() for n in v)]))
    return f"""<li class="producto" data-id="{p['id']}" data-nombre="{nombre}" data-casa="{e(p['casa'])}" data-para="{p['para']}" data-tipo="{e(p['tipo'])}" data-buscar="{buscar}">
  <img class="foto" src="assets/productos/{e(p['foto'])}" alt="Frasco de {nombre}" loading="lazy" width="320" height="400">
  <h3>{nombre}</h3>
  <p class="detalle">{e(p['casa'])}<br>{p['para']}, {e(p['tipo'].lower())}</p>
  <div class="compra">{compra}</div>
  {detalle}
</li>"""


def opciones(todas, valores):
    return f'<option value="">{todas}</option>' + "".join(f"<option>{e(v)}</option>" for v in valores)


def main():
    negocio, productos = leer("negocio.json"), leer("productos.json")
    validar(negocio, productos)
    wa = negocio["whatsapp"]
    ig = negocio["instagram"]
    cambios = {
        "NOMBRE": e(negocio["nombre"]),
        "WHATSAPP": wa,
        "CANTIDAD": str(len(productos)),
        "TIPOS": opciones("Todos los tipos", sorted({p["tipo"] for p in productos})),
        "CASAS": opciones("Todas las casas", dict.fromkeys(p["casa"] for p in productos)),
        "PRODUCTOS": "\n".join(tarjeta(p, wa) for p in productos),
        "INSTAGRAM": f'<a href="https://instagram.com/{e(ig)}">Instagram</a>' if ig else "",
    }
    plantilla = (RAIZ / "plantilla/index.html").read_text(encoding="utf-8")
    html = re.sub(r"\{\{(\w+)\}\}", lambda m: cambios[m.group(1)], plantilla)
    (RAIZ / "public/index.html").write_text(html, encoding="utf-8")
    print(f"public/index.html: {len(productos)} productos")


if __name__ == "__main__":
    main()
