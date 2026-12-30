// Dibuja el decant genérico de Alpha Aromas: 10 ml, vidrio transparente, perfume a la vista y el nombre impreso. 300 x 900 unidades.
// Corre en el navegador (ver decants.js): mide las letras de verdad para usar el tamaño más grande que quepa.
function decant(nombre, casa) {
  const esc = t => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const c = document.createElement("canvas").getContext("2d");
  const ancho = (t, letra) => { c.font = `100px ${letra}`; return c.measureText(t).width / 100; };
  const palabras = nombre.split(" "), ANCHO = 206, ALTO = 216;
  let mejor = { cuerpo: 0 };
  for (let corte = 0; corte < 1 << (palabras.length - 1); corte++) {
    const lineas = [palabras[0]];
    for (let i = 1; i < palabras.length; i++) if (corte >> (i - 1) & 1) lineas.push(palabras[i]); else lineas[lineas.length - 1] += " " + palabras[i];
    const cuerpo = Math.min(60, ANCHO / Math.max(...lineas.map(l => ancho(l, "Marcellus"))), ALTO / (lineas.length * 1.08));
    if (cuerpo > mejor.cuerpo + 1) mejor = { cuerpo, lineas };
  }
  const { cuerpo, lineas } = mejor, alto = cuerpo * 1.08, y0 = 590 - (lineas.length - 1) * alto / 2 + cuerpo * .34;
  const cCasa = Math.min(29, 200 / ancho(casa, "Jost"));
  const grad = (id, c) => `<linearGradient id="${id}">${c.map(([o, k, a = 1]) => `<stop offset="${o}" stop-color="${k}" stop-opacity="${a}"/>`).join("")}</linearGradient>`;
  const tinta = "#1a2f25", fuera = "M20 300Q20 262 66 256H234Q280 262 280 300V860Q280 890 250 890H50Q20 890 20 860Z";
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 900">
<defs>
${grad("oro", [[0, "#6d4f1c"], [.08, "#b98d3e"], [.2, "#fff0c2"], [.3, "#dcb663"], [.55, "#b48436"], [.72, "#8d6426"], [.86, "#e8c67a"], [.95, "#a77a31"], [1, "#5b4015"]])}
${grad("oro2", [[0, "#4f380f"], [.12, "#a77a31"], [.25, "#f6dfa4"], [.5, "#a87c33"], [.8, "#d9b25f"], [1, "#4a340e"]])}
${grad("vidrio", [[0, "#5f746c", .75], [.025, "#ffffff", .9], [.06, "#ffffff", .35], [.12, "#ffffff", .22], [.5, "#ffffff", .3], [.88, "#ffffff", .22], [.95, "#ffffff", .5], [.98, "#ffffff", .9], [1, "#5f746c", .75]])}
${grad("jugo", [[0, "#c98f3a", .95], [.06, "#e6b45e", .9], [.18, "#f7dc9f", .74], [.5, "#f9e3ae", .7], [.82, "#f3d08a", .76], [.95, "#dea54c", .92], [1, "#c0842f", .95]])}
<linearGradient id="hondo" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset=".6" stop-color="#b97a22" stop-opacity="0"/><stop offset="1" stop-color="#a86a18" stop-opacity=".42"/></linearGradient>
<linearGradient id="tapa" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".06" stop-color="#fff" stop-opacity="0"/><stop offset=".94" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>
<linearGradient id="brillo" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity=".8"/></linearGradient>
</defs>
<path d="${fuera}" fill="url(#vidrio)" stroke="#4d625a" stroke-opacity=".55" stroke-width="2"/>
<path d="M34 338H266V838Q266 860 244 860H56Q34 860 34 838Z" fill="url(#jugo)"/>
<path d="M34 338H266V838Q266 860 244 860H56Q34 860 34 838Z" fill="url(#hondo)"/>
<ellipse cx="150" cy="338" rx="116" ry="9" fill="#fff0c9"/><path d="M34 338a116 9 0 0 0 232 0" fill="none" stroke="#b27a28" stroke-opacity=".7" stroke-width="2"/>
<path d="M144 256V440M156 256V440" stroke="#8a6a35" stroke-opacity=".4" stroke-width="1.6"/><rect x="145" y="256" width="10" height="184" fill="#fff" opacity=".4"/>
<path d="M60 876H240" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".85"/>
<path d="M45 312V842" stroke="url(#brillo)" stroke-width="8" stroke-linecap="round"/><path d="M262 330V840" stroke="#fff" stroke-width="3.500" stroke-linecap="round" opacity=".7"/>
<text x="150" y="450" text-anchor="middle" font-family="Marcellus" font-size="62" fill="${tinta}">α</text>
<g font-family="Marcellus" font-size="${cuerpo.toFixed(1)}" fill="${tinta}" stroke="${tinta}" stroke-width=".9" text-anchor="middle">${lineas.map((l, i) => `<text x="150" y="${(y0 + i * alto).toFixed(1)}">${esc(l)}</text>`).join("")}</g>
<text x="150" y="745" text-anchor="middle" font-family="Jost" font-weight="500" font-size="${cCasa.toFixed(1)}" fill="${tinta}">${esc(casa)}</text>
<path d="M110 766H190" stroke="${tinta}" stroke-width="1.8"/>
<text x="150" y="808" text-anchor="middle" font-family="Jost" font-weight="500" font-size="36" fill="${tinta}">10 ml</text>
<rect x="76" y="226" width="148" height="34" rx="5" fill="url(#oro2)"/><path d="M76 238H224M76 248H224" stroke="#4a340e" stroke-opacity=".5" stroke-width="1.5"/>
<rect x="82" y="8" width="136" height="220" rx="9" fill="url(#oro)"/><rect x="82" y="8" width="136" height="220" rx="9" fill="url(#tapa)"/>
<path d="M82 206H218" stroke="#5b4015" stroke-opacity=".6" stroke-width="2"/>
</svg>`;
}
