(() => {
  const $ = id => document.getElementById(id);
  const telefono = document.body.dataset.whatsapp;
  const tarjetas = [...document.querySelectorAll(".producto")];
  const enlace = texto => `https://wa.me/${telefono}?text=${encodeURIComponent(texto)}`;
  const dinero = v => `$${Number.isInteger(v) ? v : v.toFixed(2)}`;
  const plano = t => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f’']/g, "");

  for (const a of document.querySelectorAll("[data-mensaje]")) a.href = enlace(a.dataset.mensaje);
  for (const a of document.querySelectorAll("[data-aviso]")) {
    const { nombre, casa } = a.closest(".producto").dataset;
    a.href = enlace(`Hola Alpha Aromas, ¿me avisas cuando llegue el decant de ${nombre} (${casa})?`);
  }

  // Filtros. Damas y Caballeros incluyen los unisex.
  const filtros = $("filtros");
  const indice = new Map(tarjetas.map(t => [t, plano(t.dataset.buscar)]));
  function filtrar() {
    const f = new FormData(filtros);
    const para = f.get("para"), tipo = f.get("tipo"), casa = f.get("casa");
    const palabras = plano(f.get("q")).split(/\s+/).filter(Boolean);
    let n = 0;
    for (const t of tarjetas) {
      const d = t.dataset;
      const ver = (!para || d.para === para || d.para === "Unisex") && (!tipo || d.tipo === tipo)
        && (!casa || d.casa === casa) && palabras.every(p => indice.get(t).includes(p));
      t.hidden = !ver;
      if (ver) n++;
    }
    $("cuenta").textContent = n === 1 ? "1 perfume" : `${n} perfumes`;
    $("nada").hidden = n > 0;
  }
  filtros.addEventListener("input", filtrar);
  filtros.addEventListener("submit", ev => ev.preventDefault());
  $("limpiar").addEventListener("click", () => { filtros.reset(); filtrar(); filtros.elements.q.focus(); });
  filtrar();

  // Pedido: clave "id|ml" -> cantidad. Solo cuenta lo que sigue a la venta.
  const CLAVE = "alpha-pedido";
  const venta = new Map();
  for (const t of tarjetas) for (const r of t.querySelectorAll(".compra input"))
    venta.set(`${t.dataset.id}|${r.value}`, { nombre: t.dataset.nombre, casa: t.dataset.casa, ml: r.value, precio: Number(r.dataset.precio) });
  const pedido = new Map();
  try {
    for (const [k, n] of JSON.parse(localStorage.getItem(CLAVE)) || [])
      if (venta.has(k) && Number.isInteger(n) && n > 0) pedido.set(k, n);
  } catch { /* pedido guardado ilegible: se empieza vacío */ }

  function boton(signo, etiqueta, clave, cambio) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = signo;
    b.setAttribute("aria-label", etiqueta);
    b.addEventListener("click", () => {
      cambiar(clave, cambio);
      const fila = [...$("lineas").children].find(l => l.dataset.clave === clave);
      (fila ? fila.querySelectorAll("button")[cambio > 0 ? 1 : 0] : $("cerrar")).focus();
    });
    return b;
  }

  function pintar() {
    let total = 0, unidades = 0;
    const texto = [], filas = [];
    for (const [clave, n] of pedido) {
      const { nombre, casa, ml, precio } = venta.get(clave);
      total += precio * n;
      unidades += n;
      texto.push(`- ${n} x ${nombre} (${casa}) ${ml} ml: ${dinero(precio * n)}`);
      const li = document.createElement("li");
      li.dataset.clave = clave;
      const titulo = document.createElement("span");
      const detalle = document.createElement("small");
      detalle.textContent = `${ml} ml, ${dinero(precio)}`;
      titulo.append(nombre, detalle);
      const cantidad = document.createElement("div");
      cantidad.className = "cantidad";
      const numero = document.createElement("span");
      numero.textContent = n;
      cantidad.append(boton("−", `Quitar uno de ${nombre} ${ml} ml`, clave, -1), numero, boton("+", `Agregar uno de ${nombre} ${ml} ml`, clave, 1));
      li.append(titulo, cantidad);
      filas.push(li);
    }
    $("lineas").replaceChildren(...filas);
    $("abrir-pedido").hidden = !unidades;
    $("abrir-pedido").textContent = `Ver pedido (${unidades}), ${dinero(total)}`;
    $("total").textContent = unidades ? `Total: ${dinero(total)}` : "Tu pedido está vacío. Agrega una fragancia para empezar.";
    $("enviar").hidden = !unidades;
    $("enviar").href = enlace(["Hola Alpha Aromas, quiero hacer este pedido:", ...texto, `Total: ${dinero(total)}`].join("\n"));
  }

  function cambiar(clave, cuanto) {
    const n = (pedido.get(clave) || 0) + cuanto;
    if (n > 0) pedido.set(clave, n); else pedido.delete(clave);
    try { localStorage.setItem(CLAVE, JSON.stringify([...pedido])); } catch { /* sin almacenamiento, sigue en memoria */ }
    pintar();
  }

  for (const t of tarjetas) t.querySelector("button.agregar")?.addEventListener("click", ev => {
    cambiar(`${t.dataset.id}|${t.querySelector(".compra input:checked").value}`, 1);
    const b = ev.currentTarget;
    b.textContent = "Agregado";
    clearTimeout(b.espera);
    b.espera = setTimeout(() => { b.textContent = "Agregar"; }, 1400);
  });
  $("abrir-pedido").addEventListener("click", () => $("pedido").showModal());
  $("cerrar").addEventListener("click", () => $("pedido").close());
  pintar();
})();
