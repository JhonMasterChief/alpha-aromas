(() => {
  // iPhone con iOS anterior a 15.4: no traen ventanas <dialog>.
  if (!window.HTMLDialogElement) for (const d of document.querySelectorAll("dialog")) {
    Object.defineProperty(d, "open", { get: () => d.hasAttribute("open") });
    d.showModal = () => d.setAttribute("open", "");
    d.close = () => { if (d.open) { d.removeAttribute("open"); d.dispatchEvent(new Event("close")); } };
  }
  const $ = id => document.getElementById(id);
  const crear = (etiqueta, props = {}, ...hijos) => {
    const n = Object.assign(document.createElement(etiqueta), props);
    n.append(...hijos);
    return n;
  };
  const { productos, aromas } = JSON.parse($("datos").textContent);
  const porId = new Map(productos.map(p => [p.id, p]));
  const tarjetas = [...document.querySelectorAll(".producto")];
  const telefono = document.body.dataset.whatsapp;
  const enlace = texto => `https://wa.me/${telefono}?text=${encodeURIComponent(texto)}`;
  const avisar = p => enlace(`Hola Alpha Aromas, ¿me avisas cuando llegue el decant de ${p.nombre} (${p.casa})?`);
  const dinero = v => `$${Number.isInteger(v) ? v : v.toFixed(2)}`;
  const plano = t => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f’']/g, "");
  const ruta = foto => `assets/productos/${foto}`;
  const PARA = { Damas: "para mujer", Caballeros: "para hombre", Unisex: "unisex" };
  const TIPOS = { "Árabes": "árabe", "Diseñador": "de diseñador", Nicho: "de nicho", "Catálogo": "de catálogo" };
  const TITULOS = { "": "Todos los perfumes", Damas: "Perfumes para mujer", Caballeros: "Perfumes para hombre", Unisex: "Perfumes unisex" };

  for (const a of document.querySelectorAll("[data-mensaje]")) a.href = enlace(a.dataset.mensaje);

  // Filtros. Mujer y Hombre incluyen los unisex, después de los propios.
  const filtros = $("filtros");
  const lista = document.querySelector(".productos");
  // Búsqueda: primero exacta; si no hay nada, tolera errores de escritura ("vainila", "latafa").
  const VACIAS = new Set("a al algo con de decant decants del el en huele huelen la las los ml olor para perfume perfumes que un una unos y".split(" "));
  const PUBLICO = { Damas: "mujer mujeres dama damas", Caballeros: "hombre hombres caballero caballeros", Unisex: "unisex mujer hombre dama caballero" };
  const separar = t => plano(t).split(/[^a-z0-9]+/).filter(Boolean);
  const sonido = t => t.replace(/gu(?=a)/g, "w").replace(/h/g, "").replace(/v/g, "b").replace(/z|c(?=[ei])/g, "s")
    .replace(/qu(?=[ei])|[cq]/g, "k").replace(/y/g, "i").replace(/(.)\1+/g, "$1");
  function distancia(a, b) {
    let fila = Array.from({ length: b.length + 1 }, (_, j) => j);
    for (let i = 1; i <= a.length; i++) {
      const nueva = [i];
      for (let j = 1; j <= b.length; j++) nueva[j] = Math.min(fila[j] + 1, nueva[j - 1] + 1, fila[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      fila = nueva;
    }
    return fila[b.length];
  }
  const indice = new Map(productos.map(p => [p.id, plano([p.nombre, p.casa, p.tipo, PUBLICO[p.para], ...p.aromas.map(a => aromas[a]),
    ...Object.values(p.notas).flat().map(n => n[0])].join(" "))]));
  const sonidos = new Map(productos.map(p => [p.id, separar(indice.get(p.id)).filter(x => x.length > 2).map(sonido)]));
  function lejania(id, palabra) {
    if (indice.get(id).includes(palabra)) return 0;
    const s = sonido(palabra), margen = s.length < 4 ? 0 : s.length < 8 ? 1 : 2;
    return Math.min(99, ...sonidos.get(id).map(x => {
      if (s.length > 2 && x.startsWith(s)) return 0;
      const d = distancia(s, x);
      return d <= margen ? d : 99;
    }));
  }
  function buscar(q) {
    const palabras = separar(q).filter(x => !VACIAS.has(x));
    const exacta = id => palabras.every(x => indice.get(id).includes(x));
    if (productos.some(p => exacta(p.id))) return { sirve: exacta, parecidos: false };
    const mejor = palabras.map(x => Math.min(...productos.map(p => lejania(p.id, x))));
    return { sirve: id => palabras.every((x, i) => mejor[i] < 99 && lejania(id, x) === mejor[i]), parecidos: true };
  }
  const ORDEN = {
    precio: (a, b) => a.precio[5] - b.precio[5],
    nombre: (a, b) => a.nombre.localeCompare(b.nombre, "es"),
  };
  let para = "";
  const TANDA = 24;
  let tope = TANDA;

  // Cada cambio de filtro vuelve a la primera tanda.
  function filtrar() { tope = TANDA; mostrar(); }
  function mostrar() {
    const f = new FormData(filtros);
    const tipo = f.get("tipo"), casa = f.get("casa"), aroma = f.get("aroma");
    const q = f.get("q").trim(), busqueda = buscar(q);
    let n = 0;
    for (const t of tarjetas) {
      const p = porId.get(t.dataset.id);
      t.hidden = !((!para || p.para === para || p.para === "Unisex") && (!tipo || p.tipo === tipo) && (!casa || p.casa === casa)
        && (!aroma || p.aromas.includes(aroma)) && busqueda.sirve(p.id));
      if (!t.hidden) n++;
    }
    const orden = ORDEN[f.get("orden")];
    const propio = p => (para && p.para !== para ? 1 : 0);
    lista.append(...[...tarjetas].sort((x, y) => {
      const a = porId.get(x.dataset.id), b = porId.get(y.dataset.id);
      return orden ? orden(a, b) : propio(a) - propio(b);
    }));
    const visibles = [...lista.children].filter(t => !t.hidden);
    for (const t of visibles.slice(tope)) t.hidden = true;
    $("ver-mas").hidden = n <= tope;
    $("ver-mas").textContent = `Ver más perfumes (faltan ${n - tope})`;
    const cuantos = n === 1 ? "1 perfume" : `${n} perfumes`;
    $("cuenta").textContent = busqueda.parecidos && n ? `${cuantos} parecidos a “${q}”` : cuantos;
    $("nada").hidden = n > 0;
    $("limpiar").hidden = !(para || tipo || casa || aroma || q);
    $("t-tienda").textContent = TITULOS[para];
  }

  $("ver-mas").addEventListener("click", () => {
    const primero = [...lista.children].filter(t => !t.hidden).length;
    tope += TANDA;
    mostrar();
    [...lista.children].filter(t => !t.hidden)[primero].querySelector("a.ver").focus({ preventScroll: true });
  });

  function elegirPara(valor) {
    para = valor;
    document.body.dataset.para = valor;
    for (const b of document.querySelectorAll(".para button")) b.setAttribute("aria-pressed", b.dataset.para === valor);
    for (const t of document.querySelectorAll(".trio")) t.hidden = t.dataset.trio !== valor;
    document.querySelector("meta[name=theme-color]").content = getComputedStyle(document.body).getPropertyValue("--fondo").trim();
    filtrar();
  }
  function limpiar() { filtros.reset(); elegirPara(""); }

  filtros.addEventListener("submit", ev => ev.preventDefault());
  document.addEventListener("input", ev => { if (ev.target.form === filtros) filtrar(); });
  // Un segundo toque sobre el mismo aroma lo quita.
  let aromaPrevio = null;
  for (const r of document.querySelectorAll("[name=aroma]")) r.addEventListener("click", () => {
    if (aromaPrevio === r) { r.checked = false; aromaPrevio = null; filtrar(); } else aromaPrevio = r;
  });
  filtros.addEventListener("reset", () => { aromaPrevio = null; });
  $("limpiar").addEventListener("click", () => { limpiar(); filtros.elements.q.focus({ preventScroll: true }); });
  for (const b of document.querySelectorAll(".para button")) b.addEventListener("click", () => elegirPara(b.dataset.para));
  if (matchMedia("(max-width:960px)").matches) $("mas-filtros").open = false;

  // Menú de arriba y enlaces del pie
  const menu = $("menu"), abrirMenu = $("abrir-menu");
  const verMenu = ver => { menu.hidden = !ver; abrirMenu.setAttribute("aria-expanded", ver); };
  abrirMenu.addEventListener("click", () => verMenu(menu.hidden));
  document.addEventListener("click", ev => { if (!ev.target.closest(".cabecera") || ev.target.closest("#menu a")) verMenu(false); });
  document.addEventListener("keydown", ev => { if (ev.key === "Escape" && !menu.hidden) { verMenu(false); abrirMenu.focus(); } });
  for (const b of document.querySelectorAll("#menu button, footer nav button")) b.addEventListener("click", () => {
    const { tipo, casa } = b.dataset;
    limpiar();
    if (tipo) for (const r of filtros.elements.tipo) r.checked = r.value === tipo;
    if (casa) filtros.elements.casa.value = casa;
    elegirPara(b.dataset.para || "");
    verMenu(false);
    $("tienda").scrollIntoView();
  });

  // Marca en el menú la sección que se está viendo
  const secciones = new IntersectionObserver(vistas => {
    for (const v of vistas) if (v.isIntersecting) {
      for (const a of document.querySelectorAll(".cabecera nav a"))
        a.getAttribute("href") === `#${v.target.id}` ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current");
      abrirMenu.classList.toggle("aqui", v.target.id === "tienda");
    }
  }, { rootMargin: "-45% 0px -50%" });
  for (const id of ["inicio", "tienda", "nosotros", "catas", "preguntas", "contacto"]) secciones.observe($(id));

  // Pedido: clave "id|ml" -> cantidad. Solo cuenta lo que sigue a la venta.
  const CLAVE = "alpha-pedido";
  const venta = new Map();
  for (const p of productos) if (!p.pronto) for (const ml of [5, 10])
    venta.set(`${p.id}|${ml}`, { nombre: p.nombre, casa: p.casa, ml, precio: p.precio[ml] });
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
    $("abrir-pedido").classList.toggle("lleno", unidades > 0);
    $("abrir-pedido").textContent = unidades ? `Pedido (${unidades})` : "Pedido";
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

  // Sirve para las tarjetas y para la ficha
  function activarCompra(zona, p) {
    const aviso = zona.querySelector("[data-aviso]");
    if (aviso) { aviso.href = avisar(p); return; }
    const b = zona.querySelector(".agregar");
    b.addEventListener("click", () => {
      cambiar(`${p.id}|${zona.querySelector("input:checked").value}`, 1);
      b.textContent = "Agregado";
      $("avisos").textContent = `${p.nombre} agregado al pedido`;
      clearTimeout(b.espera);
      b.espera = setTimeout(() => { b.textContent = "Agregar"; $("avisos").textContent = ""; }, 1400);
    });
  }
  for (const t of tarjetas) activarCompra(t.querySelector(".compra"), porId.get(t.dataset.id));

  // Ficha
  const ficha = $("ficha");
  const PISOS = { Salida: "al aplicar", "Corazón": "un rato después", Fondo: "lo que queda", Notas: "" };
  const redondo = foto => crear("img", { className: "nota", src: `assets/notas/${foto}.webp`, alt: "", width: 192, height: 192 });
  function parecidos(p) {
    const puntos = q => q.aromas.filter(a => p.aromas.includes(a)).length * 2 + (q.para === p.para ? 1 : 0) + (q.aromas[0] === p.aromas[0] ? 1 : 0);
    const cabe = q => q !== p && !q.pronto && (q.para === p.para || q.para === "Unisex" || p.para === "Unisex");
    return productos.filter(cabe).sort((a, b) => puntos(b) - puntos(a)).slice(0, 3);
  }
  const pagina = id => `perfume/${id}.html`;
  function enlaceFicha(q, ...hijos) {
    const a = crear("a", { href: pagina(q.id), className: "ver" }, ...hijos);
    a.dataset.id = q.id;
    return a;
  }
  function verFicha(id) {
    const p = porId.get(id);
    if (!p) return;
    $("f-nombre").textContent = p.nombre;
    $("f-casa").textContent = `${p.casa}. Perfume ${TIPOS[p.tipo]} ${PARA[p.para]}.`;
    $("f-texto").textContent = p.texto;
    const fotos = [[p.foto, `Frasco y decant de ${p.nombre}`], ...(p.real ? [[p.real, `Foto real del frasco de ${p.nombre}`]] : [])];
    const poner = i => {
      Object.assign($("f-foto"), { src: ruta(fotos[i][0]), alt: fotos[i][1] });
      [...$("f-miniaturas").children].forEach((b, j) => b.setAttribute("aria-pressed", i === j));
    };
    $("f-miniaturas").replaceChildren(...(fotos.length > 1 ? fotos.map(([f, alt], i) => {
      const b = crear("button", { type: "button", onclick: () => poner(i) }, crear("img", { src: ruta(f.replace(".webp", "-700.webp")), alt: "" }));
      b.setAttribute("aria-label", alt);
      return b;
    }) : []));
    poner(0);
    const compra = tarjetas.find(t => t.dataset.id === id).querySelector(".compra").cloneNode(true);
    for (const r of compra.querySelectorAll("input")) r.name = "t-ficha";
    const boton = compra.querySelector("button.agregar");
    if (boton) boton.textContent = "Agregar";
    $("f-compra").replaceChildren(...compra.childNodes);
    const nueva = $("f-compra").cloneNode(true); // sin los avisos de la ficha anterior
    $("f-compra").replaceWith(nueva);
    activarCompra(nueva, p);
    $("f-compartir").onclick = ev => compartir(ev.currentTarget, `${p.nombre}, de ${p.casa}`, new URL(pagina(p.id), location.origin + location.pathname).href);
    $("f-notas").replaceChildren(...Object.entries(p.notas).map(([piso, notas]) => crear("div", { className: "piso" },
      crear("h4", {}, piso === "Notas" ? "Todas" : piso, ...(PISOS[piso] ? [crear("small", {}, PISOS[piso])] : [])),
      crear("ul", {}, ...notas.map(([n, foto]) => crear("li", {}, redondo(foto), n.replace(/\s*\(.*?\)/g, "")))))));
    $("f-parecidos").replaceChildren(...parecidos(p).map(q => crear("li", {}, enlaceFicha(q,
      crear("span", { className: "foto" }, crear("img", { src: ruta(q.foto.replace(".webp", "-700.webp")), alt: "" })), q.nombre))));
    if (!ficha.open) ficha.showModal();
    ficha.scrollTop = ficha.querySelector(".f-datos").scrollTop = 0;
    $("f-nombre").focus({ preventScroll: true });
  }
  // Cada perfume tiene su página (perfume/asad.html), que es la que se comparte. Dentro de la
  // tienda se abre como ficha, con #p-asad en la dirección; Atrás la cierra.
  const anotar = (modo, url) => { try { history[modo](null, "", url); } catch { /* vista incrustada sin historial */ } };
  const deHash = () => location.hash.startsWith("#p-") && location.hash.slice(3);
  document.addEventListener("click", ev => {
    const a = ev.target.closest("a.ver");
    if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault();
    const id = a.dataset.id || a.closest(".producto").dataset.id;
    anotar(ficha.open ? "replaceState" : "pushState", `#p-${id}`);
    verFicha(id);
  });
  addEventListener("popstate", () => { deHash() ? verFicha(deHash()) : ficha.close(); });
  ficha.addEventListener("close", () => { if (deHash()) anotar("replaceState", location.pathname + location.search); });
  ficha.querySelector(".cerrar").addEventListener("click", () => ficha.close());
  for (const d of [ficha, $("pedido")]) d.addEventListener("click", ev => { if (ev.target === d) d.close(); });

  $("abrir-pedido").addEventListener("click", () => { verMenu(false); $("pedido").showModal(); });
  $("cerrar").addEventListener("click", () => $("pedido").close());
  limpiar();
  pintar();
  if (deHash()) verFicha(deHash());
  else if (location.hash === "#pedido") $("pedido").showModal();
})();
