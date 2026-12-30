// Dibuja el decant genérico de Alpha Aromas con el nombre del perfume. 260 x 900 unidades.
const partir = (nombre, max) => nombre.split(" ").reduce((l, p) => {
  const u = l[l.length - 1];
  if (u && (u + " " + p).length <= max) l[l.length - 1] = u + " " + p; else l.push(p);
  return l;
}, []);
const esc = t => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
module.exports = (nombre, casa) => {
  let max = 11, lineas = partir(nombre, max);
  if (lineas.length > 4) { max = 14; lineas = partir(nombre, max); }
  const largo = Math.max(...lineas.map(l => l.length));
  const cuerpo = Math.min(36, 188 / (largo * 0.52), lineas.length > 3 ? 30 : 36);
  const alto = cuerpo * 1.12, y0 = 604 - (lineas.length - 1) * alto / 2;
  const metal = (id, c) => `<linearGradient id="${id}">${c.map(([o, k]) => `<stop offset="${o}" stop-color="${k}"/>`).join("")}</linearGradient>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 900">
<defs>
${metal("oro", [[0, "#6d4f1c"], [.08, "#b98d3e"], [.2, "#fff0c2"], [.3, "#dcb663"], [.55, "#b48436"], [.72, "#8d6426"], [.86, "#e8c67a"], [.95, "#a77a31"], [1, "#5b4015"]])}
${metal("oro2", [[0, "#4f380f"], [.12, "#a77a31"], [.25, "#f6dfa4"], [.5, "#a87c33"], [.8, "#d9b25f"], [1, "#4a340e"]])}
${metal("vidrio", [[0, "#7d8f88"], [.03, "#dfe9e5"], [.09, "#ffffff"], [.16, "#e6eeeb"], [.5, "#f6faf8"], [.86, "#dde7e3"], [.95, "#ffffff"], [1, "#8b9b95"]])}
${metal("jugo", [[0, "#a8701f"], [.07, "#d99a3c"], [.16, "#f4cd85"], [.45, "#eebd68"], [.8, "#dc9f43"], [.94, "#f2c67a"], [1, "#9a641a"]])}
${metal("etiqueta", [[0, "#0b1812"], [.14, "#1d3b2f"], [.3, "#24483a"], [.62, "#183126"], [.9, "#12251c"], [1, "#08120d"]])}
<linearGradient id="fondo" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset=".7" stop-color="#7a4c10" stop-opacity=".0"/><stop offset="1" stop-color="#7a4c10" stop-opacity=".4"/></linearGradient>
<linearGradient id="tapa" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".06" stop-color="#fff" stop-opacity="0"/><stop offset=".94" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>
<clipPath id="cuerpo"><path d="M22 318Q22 282 62 274H198Q238 282 238 318V862Q238 890 210 890H50Q22 890 22 862Z"/></clipPath>
</defs>
<path d="M22 318Q22 282 62 274H198Q238 282 238 318V862Q238 890 210 890H50Q22 890 22 862Z" fill="url(#vidrio)"/>
<g clip-path="url(#cuerpo)">
  <path d="M34 352H226V842Q226 860 208 860H52Q34 860 34 842Z" fill="url(#jugo)"/>
  <path d="M34 352H226V842Q226 860 208 860H52Q34 860 34 842Z" fill="url(#fondo)"/>
  <ellipse cx="130" cy="352" rx="96" ry="9" fill="#ffe2a8"/><path d="M34 352a96 9 0 0 0 192 0" fill="none" stroke="#a8701f" stroke-opacity=".55" stroke-width="2"/>
  <rect x="123" y="274" width="14" height="566" fill="#fff" opacity=".34"/><path d="M123 274V838M137 274V838" stroke="#8a5a17" stroke-opacity=".35" stroke-width="1.5"/>
  <path d="M34 872Q130 884 226 872" stroke="#fff" stroke-width="5" fill="none" opacity=".9"/>
</g>
<path d="M46 300Q36 306 36 330V866" stroke="#fff" stroke-width="9" stroke-linecap="round" fill="none" opacity=".55"/>
<path d="M222 330V850" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".45"/>
<rect x="22" y="452" width="216" height="318" fill="url(#etiqueta)"/>
<rect x="34" y="452" width="8" height="318" fill="#fff" opacity=".13"/>
<path d="M22 464H238M22 758H238" stroke="#d9b25f" stroke-width="2.5"/>
<text x="130" y="528" text-anchor="middle" font-family="Marcellus" font-size="64" fill="#e2c98b">α</text>
<g font-family="Marcellus" font-size="${cuerpo.toFixed(1)}" fill="#fffaf0" text-anchor="middle">${lineas.map((l, i) => `<text x="130" y="${(y0 + i * alto + cuerpo * .33).toFixed(1)}">${esc(l)}</text>`).join("")}</g>
<text x="130" y="706" text-anchor="middle" font-family="Jost" font-weight="500" font-size="${Math.min(17, 330 / casa.length).toFixed(1)}" fill="#cfdacf">${esc(casa)}</text>
<text x="130" y="738" text-anchor="middle" font-family="Marcellus" font-size="17" letter-spacing="1.5" fill="#e2c98b">Alpha Aromas</text>
<rect x="60" y="246" width="140" height="32" rx="5" fill="url(#oro2)"/>
<path d="M60 257H200M60 267H200" stroke="#4a340e" stroke-opacity=".5" stroke-width="1.5"/>
<rect x="66" y="10" width="128" height="238" rx="9" fill="url(#oro)"/><rect x="66" y="10" width="128" height="238" rx="9" fill="url(#tapa)"/>
<path d="M66 226H194" stroke="#5b4015" stroke-opacity=".6" stroke-width="2"/>
</svg>`;
};
