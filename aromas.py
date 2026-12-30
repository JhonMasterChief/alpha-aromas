"""Familias de aroma: clasifica cada nota y dibuja su icono."""
import re, unicodedata

# clave: (nombre, color de fondo, color del trazo, dibujo en 24x24, palabras). El orden decide los empates.
FAMILIAS = {
    "dulce": ("Dulce", "#F3D3C4", "#8A3B1E", '<circle cx="12" cy="12" r="4.6"/><path d="M7.6 10.6 3 7.5v9l4.6-3.1M16.4 10.6 21 7.5v9l-4.6-3.1M10 9.5c2 1 3 3 2.6 6.6"/>',
              "vainill caramelo azucar praline leche tiramisu tarta goma_de_mascar miel cacao tonka regaliz almendra pistacho castana"),
    "licor": ("Café y licores", "#E3CDB4", "#5C3714", '<path d="M5 5h14l-1.6 14H6.6zM5.8 11h12.4M9 14.5h3v3"/>', "cafe conac licor ron vodka whisky yerba_mate te"),
    "acuatico": ("Acuático", "#CBE3EC", "#1B5C78", '<path d="M3 8c3-3 6 3 9 0s6 3 9 0M3 13c3-3 6 3 9 0s6 3 9 0M3 18c3-3 6 3 9 0s6 3 9 0"/>',
                 "marin acuat acuos agua_de_mar sal algas calone calipsone hielo aire_de minerales"),
    "floral": ("Floral", "#F4D5DF", "#96305A", '<circle cx="12" cy="12" r="2.4"/><path d="M12 9.6c-3-3-2-6.6 0-6.6s3 3.600 0 6.600M14.300 11.300c1-4.200 4.700-4.300 5.300-2.400s-2.300 3.900-5.300 2.400M13.400 14c4.200.300 5.300 3.900 3.700 5s-4.400-1.500-3.700-5M10.600 14c.700 3.500-2.100 6.100-3.700 5s-.500-4.700 3.700-5M9.700 11.300c-3 1.500-5.900-.500-5.300-2.400s4.300-1.800 5.300 2.400"/>',
               "flor rosa jazmin iris lirio lily violeta neroli azahar geranio magnolia peonia orquidea tuberosa mimosa heliotropo clavel fresia nenufar loto cempasuchil siempreviva hedione davana"),
    "citrico": ("Cítrico", "#F7E3A6", "#8A5A00", '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="6.800"/><path d="M12 12V5.200M12 12l5.900-3.400M12 12l5.900 3.400M12 12v6.800M12 12l-5.900 3.400M12 12 6.100 8.600"/>',
                "limon lima mandarina naranja bergamota toronja citric cidra"),
    "frutal": ("Frutal", "#F6CFC6", "#A02C2C", '<circle cx="7.500" cy="16.500" r="4"/><circle cx="16.500" cy="15.500" r="4"/><path d="M8 12.500C9 8 11 5 15 3c1 3 1.500 5.500 1.300 8.500M15 3c2-.600 4 0 5 1.800-2 1-4 .400-5-1.800"/>',
               "manzana pera frambuesa fresa afrut mango pina coco melon sandia ciruela durazno uvas lichi higo guayaba papaya maracuya grosella frut pepino"),
    "especiado": ("Especiado", "#F0D0AE", "#8C3F0C", '<path d="m12 2.500 2 6.700 6.200-3.400-3.400 6.200 6.700 2-6.700 2M12 21.500l-2-6.700-6.200 3.400 3.400-6.200-6.700-2 6.700-2-3.400-6.200 6.200 3.400zM16.800 16l3.400 2.200-6.200-3.400-2 6.700"/><circle cx="12" cy="12" r="1.800"/>',
                  "pimienta canela cardamomo jengibre nuez clavo azafran especi cilantro"),
    "cuero": ("Cuero y tabaco", "#DEC3AC", "#5A2E14", '<path d="M5 3.500c2.500 1.500 4.500 0 7 0s4.500 1.500 7 0c-1 4 1 5 1 8.500s-2 4.500-1 8.500c-2.500-1.500-4.500 0-7 0s-4.500-1.500-7 0c1-4-1-5-1-8.500s2-4.500 1-8.500z"/><path d="M8 7.500v9M16 7.500v9" stroke-dasharray="1.600 1.600"/>', "cuero gamuza tabaco"),
    "amaderado": ("Amaderado", "#DCC9AE", "#5B3A12", '<ellipse cx="12" cy="12" rx="9" ry="8.500"/><path d="M12 6.200c4 0 5.800 2.600 5.800 5.600S15 17.500 12 17.500s-5.500-2-5.500-5.300S9 6.200 12 6.200M12.300 9c2 0 2.900 1.300 2.900 2.900S14 14.700 12.200 14.700s-2.800-1.200-2.800-2.700S10.500 9 12.300 9"/>',
                  "madera cedro sandalo vetiver pachuli oud roble pino cipres akigalawood amberwood amaderad cachemira cipriol papiro abeto bambu"),
    "ambar": ("Ámbar y resinas", "#F2D08F", "#7C4A00", '<path d="M8 3.500h8l4.500 6L12 20.500 3.500 9.500zM3.500 9.500h17M8 3.500l4 6 4-6M12 9.500v11"/>', "ambar ambroxan benjui ladano incienso elemi opoponax resina"),
    "verde": ("Verde y herbal", "#D3E3C2", "#35591B", '<path d="M4 20C3 9 9 3.500 20.500 3.500 21 15 15 21 4 20zM4 20 15 9M8.500 15.500V11M12 12V7.500M8.500 15.500H13M12 12h4.500"/>',
              "hojas verdes menta lavanda salvia romero albahaca musgo laurel abrotano herbal aromatic enebro arbol"),
    "almizcle": ("Almizcle", "#E2DCE6", "#574764", '<path d="M7 18a4 4 0 0 1-.500-8 5.500 5.500 0 0 1 10.600-1.200A4.700 4.700 0 0 1 17.500 18zM9 14c1-1.500 2.500-1.500 3 0s2 1.500 3 0"/>', "almizcle aldehidos"),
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
    for clave, (*_, palabras) in FAMILIAS.items():
        for p in palabras.split():
            p = p.replace("_", " ")
            if (p in n.split()) if len(p) < 4 else re.search(r"\b" + p, n):
                return clave
    raise SystemExit(f"Nota sin familia: {nota}. Añádela en aromas.py")


def icono(clave):
    _, _, trazo, dibujo, _ = FAMILIAS[clave]
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="{trazo}" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round">{dibujo}</svg>'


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
