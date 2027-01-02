// Página de un perfume: comparte el pedido (localStorage) con la tienda.
(() => {
  const { id, nombre, casa, whatsapp } = document.body.dataset;
  const $ = i => document.getElementById(i);
  $("compartir").addEventListener("click", ev => compartir(ev.currentTarget, `${nombre}, de ${casa}`, document.querySelector("link[rel=canonical]").href));
  const agregar = $("agregar");
  if (!agregar) return;
  const CLAVE = "alpha-pedido";
  const leer = () => { try { return JSON.parse(localStorage.getItem(CLAVE)) || []; } catch { return []; } };
  const elegido = () => document.querySelector("[name=tam]:checked");
  function pintar() {
    const n = leer().reduce((t, x) => t + (x[1] > 0 ? x[1] : 0), 0);
    $("ver-pedido").textContent = n ? `Pedido (${n})` : "Pedido";
    $("ver-pedido").classList.toggle("lleno", n > 0);
  }
  function mensaje() {
    const t = elegido();
    $("pedir").href = `https://wa.me/${whatsapp}?text=${encodeURIComponent(`Hola ${document.body.dataset.tienda}, quiero el decant de ${nombre} (${casa}) de ${t.value} ml, ${t.dataset.precio}.`)}`;
  }
  for (const t of document.querySelectorAll("[name=tam]")) t.addEventListener("change", mensaje);
  agregar.addEventListener("click", () => {
    const pedido = new Map(leer()), clave = `${id}|${elegido().value}`;
    pedido.set(clave, (pedido.get(clave) || 0) + 1);
    try { localStorage.setItem(CLAVE, JSON.stringify([...pedido])); } catch { /* sin almacenamiento */ }
    agregar.textContent = "Agregado";
    $("avisos").textContent = `${nombre} agregado al pedido`;
    setTimeout(() => { agregar.textContent = "Agregar al pedido"; $("avisos").textContent = ""; }, 1400);
    pintar();
  });
  addEventListener("pageshow", () => { pintar(); mensaje(); });
})();
