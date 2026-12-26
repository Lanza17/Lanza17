// Tu leopardo: de un nombre salen unas manchas y una melodia, siempre las mismas.
// Solo suma, multiplica, divide y saca raices: esas cuentas dan igual en cualquier navegador.
// Nada de Math.sin ni Math.random, que pueden cambiar de una maquina a otra.
const {cara, lomo, zona, ancho: LW, alto: LH, iris, piezas, salidas, notas, textos} = DATOS;
const RAMPA = " .:-=+*#%@", valor = (s, k) => (s.charCodeAt(k) - 35) / 63;
const limpiar = s => s.trim().replace(/^@/, "").replace(/[^A-Za-z0-9-]/g, "").slice(0, 39);

// ---------- El azar que no es azar: un nombre, una secuencia ----------
function semilla(nombre) {
  let a = 0x811c9dc5;
  for (const c of nombre.toLowerCase()) a = Math.imul(a ^ c.charCodeAt(0), 0x01000193);
  return mezclar(a);
}
function mezclar(a) {
  a = Math.imul(a ^ a >>> 16, 0x85ebca6b); a = Math.imul(a ^ a >>> 13, 0xc2b2ae35);
  return (a ^ a >>> 16) >>> 0;
}
function dado(s) { return () => { s = s + 0x9e3779b9 | 0; return mezclar(s) / 4294967296; }; }
function ruido(s, x, y) {
  const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j;
  const p = a * a * (3 - 2 * a), q = b * b * (3 - 2 * b);
  const en = (u, w) => mezclar(s ^ Math.imul(u + 512, 0x27d4eb2d) ^ Math.imul(w + 512, 0x165667b1)) / 4294967296;
  return (en(i, j) * (1 - p) + en(i + 1, j) * p) * (1 - q) + (en(i, j + 1) * (1 - p) + en(i + 1, j + 1) * p) * q;
}

// ---------- Las manchas ----------
// Devuelve una funcion: cuanto hay de mancha en cada punto, de 0 a 1.
function manchas(nombre, ancho, alto) {
  const s = semilla(nombre), d = dado(s);
  const radio = 11 + 11 * d(), lleno = d() * .6, estira = .6 + .4 * d(), borde = 4.5 + 2.5 * d(), corte = .28 + .2 * d();
  const lugar = radio * 2 + 6, cantidad = Math.round(ancho * alto / (lugar * lugar)), puntos = [];
  for (let n = 0; n < cantidad; n++) {
    let mejor, lejos = -1;
    for (let i = 0; i < 20; i++) {
      const x = d() * ancho, y = d() * alto;
      let cerca = 1e9;
      for (const p of puntos) cerca = Math.min(cerca, (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y));
      if (cerca > lejos) { lejos = cerca; mejor = {x, y}; }
    }
    const a = d() * 2 - 1, b = d() * 2 - 1, largo = Math.sqrt(a * a + b * b);
    puntos.push({...mejor, a: largo ? a / largo : 1, b: largo ? b / largo : 0, r: radio * (.75 + .5 * d()), solida: d() < lleno, s: Math.floor(d() * 1e9)});
  }
  return (x, y) => {
    const X = x + 13 * (ruido(s, x / 24, y / 24) - .5), Y = y + 13 * (ruido(~s, x / 24, y / 24) - .5);
    let mancha = 0;
    for (const p of puntos) {
      const u = X - p.x, w = Y - p.y;
      if (u * u + w * w > 3600) continue;
      const m = u * p.a + w * p.b, n = (w * p.a - u * p.b) / estira, r = Math.sqrt(m * m + n * n);
      // Una mancha es un anillo roto o un punto lleno.
      const lejos = (p.solida ? Math.max(0, r - p.r * .4) : r - p.r * .85) / borde;
      const roto = p.solida ? 1 : Math.min(1, Math.max(0, (ruido(p.s, X / 11, Y / 11) - corte) * 7));
      mancha = Math.max(mancha, Math.max(0, 1 - lejos * lejos) * roto);
    }
    return mancha;
  };
}
const grano = k => mezclar(k) / 4294967296 - .5;
function pelar(nombre) {
  const mancha = manchas(nombre, LW * 5, LH * 7), filas = [];
  for (let y = 0; y < LH; y++) {
    let fila = "";
    for (let x = 0; x < LW; x++) {
      const k = y * LW + x, luz = valor(cara, k), z = valor(zona, k);
      if (!luz) { fila += " "; continue; }
      // La cara es siempre la misma; el resto del cuerpo lleva las manchas del nombre.
      const piel = Math.min(1, (valor(lomo, k) * .9 + luz * .35) * (1.12 - 1.05 * (z ? mancha(x * 5, y * 7) : 0)));
      fila += RAMPA[Math.round(Math.min(1, Math.max(.1, luz * (1 - z) + piel * z + grano(k) * .09)) * 9)];
    }
    filas.push(fila);
  }
  return filas;
}
// El mismo pelaje de cerca, de fondo. No se escribe debajo del leopardo ni de los textos.
const PX = 8, PY = 13, PC = 110, PF = 33;
function pelaje(nombre, largo) {
  const mancha = manchas(nombre, PC * PX / 2, PF * PY / 2), filas = [];
  for (let y = 0; y < PF; y++) {
    let fila = "";
    for (let x = 0; x < PC; x++) {
      const i = Math.floor((x * PX - 464) / 5), j = Math.floor(y * PY / 7);
      const tapado = [-3, 0, 3].some(e => i + e >= 0 && i + e < LW && j < LH && valor(cara, j * LW + i + e) > 0);
      const texto = y > 6 && y < 15 ? x * PX < Math.max(200, 64 + largo) : y > 17 && y < 32 && x * PX < 344;
      fila += tapado || texto ? " " : RAMPA[Math.round(Math.max(.08, Math.min(1, .16 + .84 * mancha(x * PX / 2, y * PY / 2) + grano(~(y * PC + x)) * .16)) * 9)];
    }
    filas.push(fila.trimEnd());
  }
  return filas;
}

// ---------- La melodia: 16 numeros del nombre pasan por el chip de contador.zarpa ----------
function contar(numero) {
  const w = [0, 1, 2, 3, 4].map(i => numero >> i & 1);
  for (const [s, a, b] of piezas) w.push(s === "&" ? w[a] & w[b] : s === "|" ? w[a] | w[b] : s === "^" ? w[a] ^ w[b] : w[a] & (1 - w[b]));
  return salidas.reduce((t, i, n) => t + (w[i] << n), 0);
}
function melodia(nombre) {
  const d = dado(~semilla(nombre));
  return Array.from({length: 16}, () => contar(Math.floor(d() * 32)));
}
function pentagrama(son) {
  return [5, 4, 3, 2, 1, 0].map(n => son.map(v => v === n ? "@ " : n % 2 ? "- " : ". ").join("").trimEnd());
}

// ---------- El dibujo: un SVG de texto, un byte por caracter ----------
const escapar = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
function dibujar(nombre) {
  const filas = pelar(nombre), ojo = new Set(iris.map(([x, y]) => y * LW + x));
  let cuerpo = "", ojos = "";
  filas.forEach((fila, y) => {
    let t = "";
    [...fila].forEach((c, x) => {
      if (ojo.has(y * LW + x)) { ojos += `<text x="${x * 5}" y="${y * 7}">#</text>`; t += " "; } else t += c;
    });
    const n = t.trim(), desde = t.length - t.trimStart().length;
    if (n) cuerpo += `<text x="${desde * 5}" y="${y * 7}"${n.length > 1 ? ` textLength="${n.length * 5}"` : ""}>${escapar(n)}</text>`;
  });
  const letra = Math.min(40, 400 / (nombre.length * .6)), ficha = semilla(nombre).toString(16).padStart(8, "0");
  const largo = nombre.length * letra * .6;
  const fondo = pelaje(nombre, largo).map((f, y) => f.trim() && `<text x="${(f.length - f.trimStart().length) * PX}" y="${y * PY + 10}" textLength="${f.trim().length * PX}">${escapar(f.trim())}</text>`).join("");
  const partitura = pentagrama(melodia(nombre)).map((f, i) =>
    `<text x="40" y="${262 + i * 15}" textLength="${f.length * 8}">${f.replace(/@/g, '<tspan class="n">@</tspan>')}</text>`).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="880" height="430" viewBox="0 0 880 430" role="img" aria-label="${textos.alt.replace("NOMBRE", nombre)}">`
    + `<style>text{white-space:pre;font-family:Consolas,'DejaVu Sans Mono',Menlo,'Liberation Mono',monospace}.f{font-size:13px;fill:#4a3819}.l{font-size:8px;font-weight:700;fill:#f0faff}.o{font-size:8px;font-weight:700;fill:#4ade80}`
    + `.o{animation:p 6.5s steps(5) 4}@keyframes p{0%,93%,100%{opacity:1}95.5%,96.5%{opacity:.08}}.s{font-size:13px;fill:#6b593d}.n{fill:#f5a524;font-weight:700}.d{font-size:13px;fill:#b5a488}@media (prefers-reduced-motion:reduce){.o{animation:none}}</style>`
    + `<defs><filter id="z"><feGaussianBlur in="SourceAlpha" stdDeviation="2.2"/><feComponentTransfer><feFuncA type="table" tableValues="${textos.curva}"/></feComponentTransfer><feComposite in="SourceGraphic" operator="in"/></filter></defs>`
    + `<rect width="880" height="430" fill="#0b0906"/><g class="f">${fondo}</g><g transform="translate(464 0)"><g class="l" filter="url(#z)">${cuerpo}</g><g class="o">${ojos}</g></g>`
    + `<text x="40" y="150" font-size="${letra.toFixed(1)}" font-weight="700" fill="#fff9ee" textLength="${largo.toFixed(1)}">${nombre}</text>`
    + `<text x="40" y="182" class="d">${textos.ficha} ${ficha}</text><g class="s">${partitura}</g>`
    + `<text x="40" y="398" class="d">${textos.pie}</text></svg>`;
}

// ---------- La pagina ----------
const $ = q => document.querySelector(q), campo = $("#nombre"), foto = $(".foto"), cuenta = $(".cuenta");
let nombre, svg;
function mostrar(texto) {
  nombre = limpiar(texto) || "Lanza17"; svg = dibujar(nombre);
  foto.src = "data:image/svg+xml," + encodeURIComponent(svg);
  foto.alt = textos.alt.replace("NOMBRE", nombre);
  $("#bajar").download = "leopardo-" + nombre.toLowerCase() + ".svg";
  $("#bajar").href = foto.src;
  cuenta.textContent = "";
}
// El nombre viaja despues del #: el navegador no se lo manda a ningun servidor.
campo.addEventListener("input", () => { callar(); mostrar(campo.value); history.replaceState(null, "", "#" + (limpiar(campo.value) && nombre)); });
addEventListener("hashchange", abrir);
function abrir() { callar(); campo.value = limpiar(location.hash.slice(1)); mostrar(campo.value); }

let ac, relojes = [], voces = [];
const boton = $("#sonar"), propio = boton.textContent;
function callar() {
  relojes.forEach(clearTimeout); relojes = [];
  voces.forEach(o => o.stop()); voces = [];
  boton.textContent = propio; cuenta.textContent = "";
}
async function sonar() {
  if (relojes.length) { callar(); return; }
  ac ??= new AudioContext();
  const son = melodia(nombre), paso = .24, fin = son.length * 2 * paso;
  boton.textContent = textos.parar;
  relojes.push(setTimeout(callar, fin * 1000 + 900));
  await ac.resume();
  if (!relojes.length) return;
  const t0 = ac.currentTime + .06;
  for (let i = 0; i < son.length * 2; i++) {
    const n = son[i % son.length], t = t0 + i * paso;
    voz("triangle", notas[n] + 24, t, .9, .2);
    voz("sine", notas[n] + 36, t, .4, .06);
    if (i % 8 === 0) voz("sine", [0, -4, 3, -2][i / 8], t, 1.7, .3);
    relojes.push(setTimeout(() => { cuenta.textContent = pentagrama(son.map((v, k) => k === i % son.length ? v : -1)).join("\n"); }, (t - ac.currentTime) * 1000));
  }
}
function voz(tipo, n, t, dura, fuerza) {
  const o = ac.createOscillator(), g = ac.createGain();
  o.type = tipo; o.frequency.value = 110 * 2 ** (n / 12);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(fuerza, t + .008); g.gain.exponentialRampToValueAtTime(.0004, t + dura);
  o.connect(g).connect(ac.destination); o.start(t); o.stop(t + dura + .02);
  o.onended = () => { voces = voces.filter(x => x !== o); };
  voces.push(o);
}
boton.addEventListener("click", sonar);
$("#copiar").addEventListener("click", async e => {
  const linea = "[![" + textos.alt.replace("NOMBRE", nombre) + "](" + $("#bajar").download + ")](" + textos.direccion + "#" + nombre + ")";
  $(".linea").textContent = linea;
  try { await navigator.clipboard.writeText(linea); e.target.textContent = textos.copiado; } catch { getSelection().selectAllChildren($(".linea")); }
});
document.body.classList.add("lista");
abrir();
