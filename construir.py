#!/usr/bin/env python3
"""Genera public/index.html y public/creditos.html con los datos de data/. Uso: python3 construir.py"""
import json, re, sys
from collections import Counter
from html import escape as e
from pathlib import Path

from aromas import FAMILIAS, descripcion, familias_de, foto, sencillo

RAIZ = Path(__file__).resolve().parent
FOTOS = RAIZ / "public/assets/productos"
PARA = ("Damas", "Caballeros", "Unisex")
TIPOS = ("Árabes", "Diseñador", "Nicho", "Catálogo")
MIN_AROMA = 4  # un aroma sale en los filtros si lo tienen al menos estos perfumes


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
        if p["tipo"] not in TIPOS:
            sys.exit(f"{p['id']}: 'tipo' debe ser {', '.join(TIPOS)}")
        if not p["notas"]:
            sys.exit(f"{p['id']}: faltan las notas")
        for campo in ("precio_5ml", "precio_10ml"):
            if not isinstance(p[campo], (int, float)) or p[campo] <= 0:
                sys.exit(f"{p['id']}: revisa {campo}")
        for foto in filter(None, (p["foto"], p.get("foto_real"))):
            if not (FOTOS / foto).is_file() or foto.endswith(".webp") and not (FOTOS / foto.replace(".webp", "-700.webp")).is_file():
                sys.exit(f"{p['id']}: falta la foto {foto}")
    if set(negocio["portada"]) != {"Todos", *PARA}:
        sys.exit("portada: deben estar Todos, Damas, Caballeros y Unisex")
    for i in (i for grupo in negocio["portada"].values() for i in grupo):
        if i not in vistos:
            sys.exit(f"portada: no existe el perfume {i}")


def fuentes(foto, medidas):
    """Versión chica para tarjetas y teléfonos, grande para lo demás."""
    chica = foto.replace(".webp", "-700.webp")
    return f'src="assets/productos/{chica}" srcset="assets/productos/{chica} 700w, assets/productos/{foto} 1600w" sizes="{medidas}"'


def tarjeta(p):
    nombre, i = e(p["nombre"]), p["id"]
    aromas = familias_de(p["notas"])
    if p["pronto"]:
        compra = '<p class="pronto">Llegará pronto</p><a class="agregar" data-aviso href="#" target="_blank" rel="noopener">Avísame</a>'
    else:
        tallas = "".join(
            f'<label><input type="radio" name="t-{i}" value="{ml}"{" checked" if ml == 5 else ""}>'
            f'<span>{ml} ml <b>{dinero(p[f"precio_{ml}ml"])}</b></span></label>' for ml in (5, 10))
        compra = (f'<fieldset><legend class="oculto">Tamaño de {nombre}</legend>{tallas}</fieldset>'
                  f'<button class="agregar" type="button" aria-label="Agregar {nombre} al pedido">Agregar</button>')
    return f"""<li class="producto" data-id="{i}">
  <a class="ver" href="#p-{i}"><span class="foto"><img {fuentes(p['foto'], '(max-width:700px) 45vw, 330px')} alt="" loading="lazy" width="700" height="700"></span>
  <h3>{nombre}</h3></a>
  <p class="detalle">{e(p['casa'])}<span>{', '.join(FAMILIAS[a][0].lower() for a in aromas[:3]).capitalize()}</span></p>
  <div class="compra">{compra}</div>
</li>"""


def ficha(p):
    """Lo que tienda.js necesita de cada perfume."""
    return {
        "id": p["id"], "nombre": p["nombre"], "casa": p["casa"], "para": p["para"], "tipo": p["tipo"],
        "precio": {"5": p["precio_5ml"], "10": p["precio_10ml"]}, "pronto": p["pronto"],
        "foto": p["foto"], "real": p.get("foto_real", ""),
        "aromas": familias_de(p["notas"]), "texto": descripcion(p["notas"]),
        "notas": {k: [[n, foto(n)] for n in v] for k, v in p["notas"].items()},
    }


def heroe(negocio, por_id):
    grupos = []
    for para, ids in negocio["portada"].items():
        figuras = "".join(
            f'<a href="#p-{i}" class="ver"><img {fuentes(por_id[i]["foto"], "(max-width:960px) 50vw, 30vw")} alt="{e(por_id[i]["nombre"])}, {e(por_id[i]["casa"])}" width="1600" height="1600"'
            f'{"" if para == "Todos" else " loading=lazy"}></a>' for i in ids)
        grupos.append(f'<div class="trio" data-trio="{"" if para == "Todos" else para}"{"" if para == "Todos" else " hidden"}>{figuras}</div>')
    return "\n".join(grupos)


def radios(nombre, todas, valores, cuenta):
    filas = [("", todas, sum(cuenta.values()))] + [(v, v, cuenta[v]) for v in valores]
    return "".join(f'<label><input type="radio" name="{nombre}" value="{e(v)}"{"" if v else " checked"}><span>{e(t)} <small>{n}</small></span></label>'
                   for v, t, n in filas)


def main():
    negocio, productos = leer("negocio.json"), leer("productos.json")
    validar(negocio, productos)
    tipos, casas = Counter(p["tipo"] for p in productos), Counter(p["casa"] for p in productos)
    aromas = Counter(a for p in productos for a in familias_de(p["notas"]))
    aromas = [a for a, n in aromas.most_common() if n >= MIN_AROMA]
    orden_casas = sorted(casas, key=sencillo)
    atajo = lambda campo, v: f'<button type="button" data-{campo}="{e(v)}">{e(v)}</button>'
    datos = {"productos": [ficha(p) for p in productos],
             "aromas": {k: f[0] for k, f in FAMILIAS.items()}}
    ig = negocio["instagram"]
    cambios = {
        "NOMBRE": e(negocio["nombre"]),
        "WHATSAPP": negocio["whatsapp"],
        "CANTIDAD": str(len(productos)),
        "DESDE": dinero(min(p["precio_5ml"] for p in productos)),
        "HEROE": heroe(negocio, {p["id"]: p for p in productos}),
        "MENU_TIPOS": "".join(atajo("tipo", t) for t in sorted(tipos, key=sencillo)),
        "MENU_CASAS": "".join(atajo("casa", c) for c in orden_casas),
        "AROMAS": "".join(
            f'<label><input type="radio" name="aroma" value="{a}" form="filtros"><img class="nota" src="assets/notas/{FAMILIAS[a][1]}.webp" alt="" width="192" height="192">{FAMILIAS[a][0]}</label>' for a in aromas),
        "TIPOS": radios("tipo", "Todos", sorted(tipos, key=sencillo), tipos),
        "CASAS": '<option value="">Todas las casas</option>' + "".join(f'<option value="{e(c)}">{e(c)} ({casas[c]})</option>' for c in orden_casas),
        "PRODUCTOS": "\n".join(map(tarjeta, productos)),
        "DATOS": json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        "INSTAGRAM": f'<a href="https://instagram.com/{e(ig)}" target="_blank" rel="noopener">Instagram</a>' if ig else "",
    }
    cambios["CREDITOS"] = "\n".join(
        f'<li><img class="nota" src="assets/notas/{k}.webp" alt="" loading="lazy" width="192" height="192"><span><a href="{e(c["enlace"])}" target="_blank" rel="noopener">{e(c["titulo"])}</a>, de {e(c["autor"])}</span></li>'
        for k, c in leer("notas.json")["creditos"].items())
    for pagina in ("index.html", "creditos.html"):
        plantilla = (RAIZ / "plantilla" / pagina).read_text(encoding="utf-8")
        html = re.sub(r"\{\{(\w+)\}\}", lambda m: cambios[m.group(1)], plantilla)
        (RAIZ / "public" / pagina).write_text(html, encoding="utf-8")
    print(f"public/index.html: {len(productos)} productos")


if __name__ == "__main__":
    main()
