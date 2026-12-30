// node decants.js <carpeta>: guarda un PNG transparente del decant de cada perfume.
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), decant = require("./decant");
const raiz = path.join(__dirname, ".."), salida = process.argv[2];
const fuente = (n, f) => `@font-face{font-family:${n};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(raiz, "public/assets/fuentes", f)).toString("base64")})${n === "Jost" ? ";font-weight:100 900" : ""}}`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 260, height: 900 }, deviceScaleFactor: 1.4 });
  await p.setContent(`<style>${fuente("Marcellus", "marcellus.woff2")}${fuente("Jost", "jost.woff2")}body{margin:0}svg{display:block;width:260px}</style><div id=d></div>`);
  fs.mkdirSync(salida, { recursive: true });
  for (const x of JSON.parse(fs.readFileSync(path.join(raiz, "data/productos.json")))) {
    await p.evaluate(async s => { d.innerHTML = s; await document.fonts.ready; }, decant(x.nombre, x.casa));
    await p.screenshot({ path: path.join(salida, x.id + ".png"), omitBackground: true });
  }
  await b.close();
})();
