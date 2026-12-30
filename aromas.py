"""Familias de aroma: clasifica cada nota y le busca su foto."""
import json, re, unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NOTAS = RAIZ / "public/assets/notas"
COMPARTEN = {n: clave for clave, notas in json.loads((RAIZ / "data/notas.json").read_text(encoding="utf-8"))["comparten"].items() for n in notas}

# clave: (nombre, foto en public/assets/notas, palabras). El orden decide los empates.
FAMILIAS = {
    "dulce": ("Dulce", "caramelo",
        "vainill caramelo azucar praline leche tiramisu tarta goma_de_mascar miel cacao tonka regaliz almendra pistacho castana"),
    "licor": ("Café y licores", "cafe",
        "cafe conac licor ron vodka whisky yerba_mate te"),
    "acuatico": ("Acuático", "mar",
        "marin acuat acuos agua_de_mar sal algas calone calipsone hielo aire_de minerales"),
    "floral": ("Floral", "rosa",
        "flor rosa jazmin iris lirio lily violeta neroli azahar geranio magnolia peonia orquidea tuberosa mimosa heliotropo clavel fresia nenufar loto cempasuchil siempreviva hedione davana"),
    "citrico": ("Cítrico", "naranja",
        "limon lima mandarina naranja bergamota toronja citric cidra"),
    "frutal": ("Frutal", "fresa",
        "manzana pera frambuesa fresa afrut mango pina coco melon sandia ciruela durazno uvas lichi higo guayaba papaya maracuya grosella frut pepino"),
    "especiado": ("Especiado", "especias",
        "pimienta canela cardamomo jengibre nuez clavo azafran especi cilantro"),
    "cuero": ("Cuero y tabaco", "cuero",
        "cuero gamuza tabaco"),
    "amaderado": ("Amaderado", "maderas",
        "madera cedro sandalo vetiver pachuli oud roble pino cipres akigalawood amberwood amaderad cachemira cipriol papiro abeto bambu"),
    "ambar": ("Ámbar y resinas", "ambar",
        "ambar ambroxan benjui ladano incienso elemi opoponax resina"),
    "verde": ("Verde y herbal", "menta",
        "hojas verdes menta lavanda salvia romero albahaca musgo laurel abrotano herbal aromatic enebro arbol"),
    "almizcle": ("Almizcle", "almizcle",
        "almizcle aldehidos"),
}
# Los que confunden por una palabra compartida.
FIJAS = {"rosas": "floral", "etil vainillina": "dulce", "madera de cachemira": "amaderado", "resina de abeto": "ambar", "hojas de pachuli": "amaderado",
         "bayas de enebro": "verde", "flor de jengibre": "floral", "te": "licor", "ron": "licor", "sal": "acuatico", "agua de coco": "frutal", "lirio de agua": "floral",
         "limon y merengue": "dulce", "tarta de limon y merengue": "dulce", "arbol de higuera": "verde", "aceite de naranja": "citrico",
         "flor de azahar del naranjo": "floral", "almizcle ambreta": "almizcle", "pimienta rosa": "especiado", "sal de mar": "acuatico"}


def sencillo(t):
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
    return re.sub(r"\s*\(.*?\)", "", t).strip()


def familia(nota):
    n = sencillo(nota)
    if n in FIJAS:
        return FIJAS[n]
    for clave, (_, _, palabras) in FAMILIAS.items():
        for p in palabras.split():
            p = p.replace("_", " ")
            if (p in n.split()) if len(p) < 4 else re.search(r"\b" + p, n):
                return clave
    raise SystemExit(f"Nota sin familia: {nota}. Añádela en aromas.py")


def foto(nota):
    """Foto del ingrediente. En data/notas.json están los créditos y las notas que comparten foto."""
    n = sencillo(nota)
    clave = COMPARTEN.get(n, n.replace(" ", "-"))
    if not (NOTAS / f"{clave}.webp").is_file():
        raise SystemExit(f"Nota sin foto: {nota}. Añade public/assets/notas/{clave}.webp, o en 'comparten' de data/notas.json di qué foto usa")
    return clave


def familias_de(notas):
    """Familias con dos notas o más, de mayor a menor; si no hay, la primera."""
    cuenta = {}
    for grupo in notas.values():
        for n in grupo:
            f = familia(n)
            cuenta[f] = cuenta.get(f, 0) + 1
    orden = sorted(cuenta, key=lambda f: -cuenta[f])
    return [f for f in orden if cuenta[f] > 1] or orden[:1]


def lista(notas, maximo=3):
    n = [re.sub(r"\s*\(.*?\)", "", x) for x in notas[:maximo]]
    n = [x[0].lower() + x[1:] for x in n]
    if len(n) == 1:
        return n[0]
    y = "e" if re.match(r"h?i(?!e)", sencillo(n[-1])) else "y"
    return f"{', '.join(n[:-1])} {y} {n[-1]}"


def descripcion(notas):
    if "Notas" in notas:
        return f"Huele a {lista(notas['Notas'], 4)}."
    frases = []
    if "Salida" in notas:
        frases.append(f"Abre con {lista(notas['Salida'])}.")
    if "Corazón" in notas:
        frases.append(f"En el corazón, {lista(notas['Corazón'])}.")
    if "Fondo" in notas:
        f = notas["Fondo"]
        frases.append(f"Al secar {'queda' if len(f) == 1 else 'quedan'} {lista(f)}.")
    return " ".join(frases)
