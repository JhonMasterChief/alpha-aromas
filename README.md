# Alpha Aromas

Página web de Alpha Aromas: decants de perfumes originales, con pedido por WhatsApp. Es un proyecto independiente.

- `data/negocio.json`: WhatsApp (solo números, con código de país) e Instagram. Si Instagram está vacío no se muestra.
- `data/productos.json`: perfumes, precios de 5 y 10 ml y notas. Con `"pronto": true` sale "Llegará pronto".
- `public/assets/productos/`: fotos. El nombre del archivo va en el campo `foto`.
- `python3 construir.py`: genera `public/index.html`, que no se edita a mano.
