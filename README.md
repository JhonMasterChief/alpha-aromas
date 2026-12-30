# Alpha Aromas

Página web de Alpha Aromas: decants de perfumes originales, con pedido por WhatsApp. Es un proyecto independiente.

- `data/negocio.json`: WhatsApp (solo números, con código de país) e Instagram. Si Instagram está vacío no se muestra. `portada` dice qué tres perfumes salen arriba con cada botón (Todos, Damas, Caballeros, Unisex).
- `data/productos.json`: perfumes, precios de 5 y 10 ml y notas. Con `"pronto": true` sale "Llegará pronto".
- `public/assets/productos/`: fotos. El nombre del archivo va en el campo `foto`, y cada una lleva al lado su versión de 700 px (`nombre-700.webp`).
- `public/assets/notas/`: foto de cada ingrediente. `data/notas.json` dice qué notas comparten foto y guarda título, autor y enlace de cada una; la licencia (CC BY 2.0) exige mostrarlos, y salen en `creditos.html`. `incienso` y `tonka` son dibujos 3D propios. Sin foto fiel se usó una parecida: clavo de olor (especias), pachulí (ortiga), vetiver (raíces), azafrán (crocus), oud (corteza), sándalo (virutas), ámbar gris (guijarros).
- `python3 construir.py`: genera `public/index.html` y `public/creditos.html`, que no se editan a mano.
- `aromas.py`: agrupa las notas por familia de aroma, les busca su foto y redacta la descripción a partir de las notas. Si una nota nueva no tiene familia o foto, `construir.py` avisa.
- `fotos/`: arma las fotos de frasco y decant. `node decants.js <carpeta>` dibuja los decants con su nombre y `python3 componer.py <recortes> <decants>` los une a los frascos recortados (PNG sin fondo).
- Colores: variables al inicio de `public/assets/estilo.css`, uno por cada opción de Mujer y Hombre.
