#!/usr/bin/env python3
"""Genera la tienda, una página por perfume, los créditos, las imágenes para compartir y el mapa del sitio.
Uso: python3 construir.py (necesita Pillow: pip install pillow)"""
import json, re, sys
from collections import Counter
from html import escape as e
from pathlib import Path
from urllib.parse import quote

from compartir import imagen_perfume, imagen_tienda, limpiar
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


def fuentes(foto, medidas, base=""):
    """Versión chica para tarjetas y teléfonos, grande para lo demás."""
    chica = foto.replace(".webp", "-700.webp")
    return f'src="{base}assets/productos/{chica}" srcset="{base}assets/productos/{chica} 700w, {base}assets/productos/{foto} 1600w" sizes="{medidas}"'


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
  <a class="ver" href="perfume/{i}.html"><span class="foto"><img {fuentes(p['foto'], '(max-width:700px) 45vw, 330px')} alt="" loading="lazy" width="700" height="700"></span>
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
            f'<a href="perfume/{i}.html" data-id="{i}" class="ver"><img {fuentes(por_id[i]["foto"], "(max-width:960px) 50vw, 30vw")} alt="{e(por_id[i]["nombre"])}, {e(por_id[i]["casa"])}" width="1600" height="1600"'
            f'{"" if para == "Todos" else " loading=lazy"}></a>' for i in ids)
        grupos.append(f'<div class="trio" data-trio="{"" if para == "Todos" else para}"{"" if para == "Todos" else " hidden"}>{figuras}</div>')
    return "\n".join(grupos)


PISOS = {"Salida": "al aplicar", "Corazón": "un rato después", "Fondo": "lo que queda", "Notas": ""}
FRASE_TIPO = {"Árabes": "árabe", "Diseñador": "de diseñador", "Nicho": "de nicho", "Catálogo": "de catálogo"}
FRASE_PARA = {"Damas": "para mujer", "Caballeros": "para hombre", "Unisex": "unisex"}


def parecidos(p, productos):
    """La misma regla que usa la ficha en tienda.js."""
    mios = familias_de(p["notas"])
    def puntos(q):
        suyos = familias_de(q["notas"])
        return 2 * sum(a in mios for a in suyos) + (q["para"] == p["para"]) + (suyos[:1] == mios[:1])
    cabe = [q for q in productos if q is not p and not q["pronto"] and (q["para"] == p["para"] or "Unisex" in (q["para"], p["para"]))]
    return sorted(cabe, key=puntos, reverse=True)[:3]


def pagina_perfume(p, productos, negocio, plantilla):
    sitio, nombre, casa = negocio["sitio"], p["nombre"], p["casa"]
    url = f"{sitio}/perfume/{p['id']}.html"
    p5, p10 = dinero(p["precio_5ml"]), dinero(p["precio_10ml"])
    texto = descripcion(p["notas"])
    imagen = imagen_perfume(p, p5, p10)
    wa = lambda m: e(f"https://wa.me/{negocio['whatsapp']}?text={quote(m)}")
    if p["pronto"]:
        aviso = f"Hola {negocio['nombre']}, ¿me avisas cuando llegue el decant de {nombre} ({casa})?"
        compra = f'<p class="pronto">Llegará pronto</p><a class="agregar" href="{wa(aviso)}" target="_blank" rel="noopener">Avísame</a>'
        titulo, resumen = f"{nombre} de {casa}, llega pronto", f"Decant de {nombre}, de {casa}. Llegará pronto. {texto}"
    else:
        tallas = "".join(f'<label><input type="radio" name="tam" value="{ml}" data-precio="{precio}"{" checked" if ml == 5 else ""}><span>{ml} ml <b>{precio}</b></span></label>'
                         for ml, precio in ((5, p5), (10, p10)))
        pedir = f"Hola {negocio['nombre']}, quiero el decant de {nombre} ({casa}) de 5 ml, {p5}."
        compra = (f'<fieldset><legend class="oculto">Tamaño</legend>{tallas}</fieldset>'
                  f'<button class="agregar" type="button" id="agregar">Agregar al pedido</button>'
                  f'<a class="agregar" id="pedir" href="{wa(pedir)}" target="_blank" rel="noopener">Pedir por WhatsApp</a>')
        titulo, resumen = f"{nombre} de {casa}, decant desde {p5}", f"Decant de {nombre}, de {casa}: 5 ml a {p5} y 10 ml a {p10}. {texto}"
    notas = "".join(
        f'<div class="piso"><h3>{"Todas" if piso == "Notas" else piso}{f"<small>{PISOS[piso]}</small>" if PISOS.get(piso) else ""}</h3><ul>'
        + "".join(f'<li><img class="nota" src="../assets/notas/{foto(n)}.webp" alt="" loading="lazy" width="192" height="192">{e(re.sub(r"\s*\(.*?\)", "", n))}</li>' for n in lista)
        + "</ul></div>" for piso, lista in p["notas"].items())
    ld = {"@type": "Product", "name": f"{nombre}, decant", "description": texto,
          "brand": {"@type": "Brand", "name": casa}, "image": f"{sitio}/{imagen}",
          "offers": [{"@type": "Offer", "name": f"{ml} ml", "url": url, "price": f"{p[f'precio_{ml}ml']:.2f}", "priceCurrency": "USD",
                      "availability": "https://schema.org/" + ("OutOfStock" if p["pronto"] else "InStock")} for ml in (5, 10)]}
    migas = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": negocio["nombre"], "item": f"{sitio}/"},
        {"@type": "ListItem", "position": 2, "name": nombre, "item": url}]}
    ld = {"@context": "https://schema.org", "@graph": [ld, migas]}
    cambios = {
        "TITULO": e(titulo), "TITULO_GOOGLE": e(titulo_google(p, p5, negocio["nombre"])), "RESUMEN": e(recortar(resumen)), "URL": url, "SITIO": sitio, "IMAGEN": imagen, "TIENDA": e(negocio["nombre"]),
        "ID": p["id"], "NOMBRE": e(nombre), "CASA": e(casa), "ENTREGAS": e(negocio["entregas"]), "PARA": "" if p["para"] == "Unisex" else p["para"], "WHATSAPP": negocio["whatsapp"],
        "FOTO": fuentes(p["foto"], "(max-width:960px) 100vw, 50vw", "../"), "FRASE": e(f"{casa}. Perfume {FRASE_TIPO[p['tipo']]} {FRASE_PARA[p['para']]}."),
        "TEXTO": e(texto), "COMPRA": compra, "NOTAS": notas,
        "PARECIDOS": "".join(f'<li><a class="ver" href="{q["id"]}.html"><span class="foto"><img {fuentes(q["foto"], "(max-width:700px) 45vw, 330px", "../")} alt="" loading="lazy" width="700" height="700"></span>{e(q["nombre"])}</a></li>'
                             for q in parecidos(p, productos)),
        "LD": json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c"),
    }
    return rellenar(plantilla, cambios), imagen


def titulo_google(p, p5, tienda):
    """Google corta los títulos cerca de las 60 letras: se quita primero el precio, nunca el perfume."""
    base = f"{p['nombre']} de {p['casa']}"
    colas = (", llega pronto", "") if p["pronto"] else (f", decant desde {p5}", ", decant", "")
    return next((t for c in colas if len(t := f"{base}{c} | {tienda}") <= 60), f"{base} | {tienda}")


def recortar(texto, tope=155):
    """Google corta las descripciones cerca de las 155 letras: se acorta en un punto o, si no, en una coma."""
    if len(texto) > tope:
        punto, coma = texto.rfind(". ", 0, tope), texto.rfind(",", 0, tope)
        texto = texto[:punto if punto > 90 else coma] + "."
    return texto


def rellenar(plantilla, cambios):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: cambios[m.group(1)], plantilla)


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
    portada = [p for i in negocio["portada"]["Todos"] for p in productos if p["id"] == i]
    imagenes = [imagen_tienda(portada, len(productos), dinero(min(p["precio_5ml"] for p in productos)))]
    cambios = {
        "SITIO": negocio["sitio"], "IMAGEN": imagenes[0],
        "NOMBRE": e(negocio["nombre"]),
        "WHATSAPP": negocio["whatsapp"],
        "CANTIDAD": str(len(productos)),
        "DESDE": dinero(min(p["precio_5ml"] for p in productos)),
        "HEROE": heroe(negocio, {p["id"]: p for p in productos}),
        "MENU_TIPOS": "".join(atajo("tipo", t) for t in sorted(tipos, key=sencillo)),
        "MENU_CASAS": "".join(atajo("casa", c) for c in orden_casas),
        "AROMAS": "".join(
            f'<label><input type="radio" name="aroma" value="{a}" form="filtros"><img class="nota" src="assets/aromas/{a}.webp" alt="" width="216" height="216">{FAMILIAS[a][0]}</label>' for a in aromas),
        "TIPOS": radios("tipo", "Todos", sorted(tipos, key=sencillo), tipos),
        "CASAS": '<option value="">Todas las casas</option>' + "".join(f'<option value="{e(c)}">{e(c)} ({casas[c]})</option>' for c in orden_casas),
        "PRODUCTOS": "\n".join(map(tarjeta, productos)),
        "DATOS": json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        "ENTREGAS": e(negocio["entregas"]),
        "INSTAGRAM": f'<a href="https://instagram.com/{e(ig)}" target="_blank" rel="noopener">Instagram</a>' if ig else "",
    }
    tienda_ld = {"@context": "https://schema.org", "@type": "OnlineStore", "name": negocio["nombre"], "url": f"{negocio['sitio']}/",
                 "logo": f"{negocio['sitio']}/assets/icono-180.png", "image": f"{negocio['sitio']}/{imagenes[0]}", "telephone": f"+{negocio['whatsapp']}",
                 "description": f"Decants de 5 y 10 ml de {len(productos)} perfumes originales. Entregas en {negocio['entregas']}. Los pedidos se hacen por WhatsApp.",
                 "areaServed": {"@type": "City", "name": negocio["entregas"]},
                 **({"sameAs": [f"https://instagram.com/{ig}"]} if ig else {})}
    cambios["LD_TIENDA"] = json.dumps(tienda_ld, ensure_ascii=False).replace("<", "\\u003c")
    creditos = leer("notas.json")
    cambios["CREDITOS"] = "\n".join(
        f'<li><img class="nota" src="assets/{carpeta}/{k}.webp" alt="" loading="lazy" width="192" height="192"><span><a href="{e(c["enlace"])}" target="_blank" rel="noopener">{e(c["titulo"])}</a>, de {e(c["autor"])}</span></li>'
        for carpeta, grupo in (("notas", "creditos"), ("aromas", "creditos_aromas")) for k, c in creditos[grupo].items())
    for pagina in ("index.html", "creditos.html", "404.html"):
        plantilla = (RAIZ / "plantilla" / pagina).read_text(encoding="utf-8")
        (RAIZ / "public" / pagina).write_text(rellenar(plantilla, cambios), encoding="utf-8")

    carpeta = RAIZ / "public/perfume"
    carpeta.mkdir(exist_ok=True)
    plantilla = (RAIZ / "plantilla/perfume.html").read_text(encoding="utf-8")
    for p in productos:
        html, imagen = pagina_perfume(p, productos, negocio, plantilla)
        (carpeta / f"{p['id']}.html").write_text(html, encoding="utf-8")
        imagenes.append(imagen)
    for vieja in carpeta.glob("*.html"):
        if vieja.stem not in {p["id"] for p in productos}:
            vieja.unlink()
    limpiar(imagenes)

    urls = [f"{negocio['sitio']}/"] + [f"{negocio['sitio']}/perfume/{p['id']}.html" for p in productos]
    (RAIZ / "public/sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (RAIZ / "public/robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {negocio['sitio']}/sitemap.xml\n", encoding="utf-8")
    # La tienda en texto simple, para asistentes que leen la web
    filas = "".join(f"- [{p['nombre']}, de {p['casa']}]({negocio['sitio']}/perfume/{p['id']}.html): "
                    + ("llegará pronto" if p["pronto"] else f"5 ml {dinero(p['precio_5ml'])}, 10 ml {dinero(p['precio_10ml'])}") + f". {descripcion(p['notas'])}\n" for p in productos)
    (RAIZ / "public/llms.txt").write_text(f"""# {negocio['nombre']}

> Tienda en línea de decants de 5 y 10 ml de {len(productos)} perfumes originales. Entregas en la ciudad de {negocio['entregas']}. Los pedidos, las entregas y las catas se coordinan por WhatsApp.

- WhatsApp: +{negocio['whatsapp']}
- Precios en dólares (USD). Recibes el perfume en un envase pequeño con atomizador, no el frasco original.
- Tienda: {negocio['sitio']}/

## Perfumes

{filas}""", encoding="utf-8")
    print(f"public/: tienda y {len(productos)} páginas de perfume")


if __name__ == "__main__":
    main()
