# Alpha Aromas

Página web de Alpha Aromas: decants de perfumes originales, con pedido por WhatsApp. Es un proyecto independiente.

- `data/negocio.json`: WhatsApp (solo números, con código de país) e Instagram. Si Instagram está vacío no se muestra. `portada` dice qué tres perfumes salen arriba con cada botón (Todos, Damas, Caballeros, Unisex).
- `data/productos.json`: perfumes, precios de 5 y 10 ml y notas. Con `"pronto": true` sale "Llegará pronto".
- `public/assets/productos/`: fotos. El nombre del archivo va en el campo `foto`, y cada una lleva al lado su versión de 700 px (`nombre-700.webp`).
- `public/assets/aromas/`: textura en primer plano de cada aroma del filtro, con el nombre de su clave en `aromas.py`.
- `public/assets/notas/`: textura en primer plano de cada ingrediente. `data/notas.json` dice qué notas comparten textura y guarda título, autor y enlace de cada foto original; la licencia (CC BY 2.0) exige mostrarlos, y salen en `creditos.html`. Sin foto fiel se usó un material parecido: pachulí (ortiga), vetiver y regaliz (raíces), azafrán (crocus), oud (corteza), sándalo (virutas), roble y cedro (troncos cortados), ámbar gris (guijarros), haba tonka (cacao), ámbar (miel), incienso (resina), yerba mate (hierbas), vodka (agua), licor (whisky).
- `python3 construir.py`: genera la tienda (`public/index.html`), una página por perfume (`public/perfume/`), las imágenes para compartir con foto y precio (`public/assets/compartir/`), `public/creditos.html`, la página de error (`public/404.html`), `public/llms.txt` (la tienda en texto simple) y el mapa del sitio. Nada de eso se edita a mano. Necesita Pillow (`pip install pillow`).
- `compartir.py`: diseño de esas imágenes. Hay que volver a correr `construir.py` al cambiar un precio o una foto.
- `plantilla/`: la tienda y la página de un perfume. Si cambia el dominio, se cambia `sitio` en `data/negocio.json`.
- `aromas.py`: agrupa las notas por familia de aroma, les busca su foto y redacta la descripción a partir de las notas. Si una nota nueva no tiene familia o foto, `construir.py` avisa.
- `fotos/`: arma las fotos de frasco y decant. `node decants.js <carpeta>` dibuja los decants con su nombre y `python3 componer.py <recortes> <decants>` los une a los frascos recortados (PNG sin fondo).
- Colores: variables al inicio de `public/assets/estilo.css`, uno por cada opción de Mujer y Hombre.
