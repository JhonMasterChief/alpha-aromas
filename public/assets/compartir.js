// Botón Compartir: abre el menú del teléfono o, si no existe, copia el enlace.
async function compartir(boton, titulo, url) {
  if (navigator.share) {
    try { await navigator.share({ title: titulo, url }); } catch { /* la persona cerró el menú */ }
    return;
  }
  const texto = boton.textContent;
  try { await navigator.clipboard.writeText(url); boton.textContent = "Enlace copiado"; }
  catch { prompt("Copia el enlace:", url); }
  setTimeout(() => { boton.textContent = texto; }, 1800);
}
