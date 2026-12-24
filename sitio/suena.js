// El leopardo que suena. Todo lo que se ve es texto: cada cuadro se escribe como caracteres.
// El pelaje es agua: una grilla de alturas con la ecuacion de onda. El mouse y cada nota la empujan.
const {luz, ancho: LW, alto: LH, ojos, piel, chip, piezas, salidas, notas} = DATOS;
const RAMPA = " .:-=+*#%@", $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const lum = Float32Array.from(luz, c => (c.charCodeAt(0) - 35) / 63);
const FILAS_LEO = 60, PN = piel.length, PM = piel[0].length;
const grises = $$(".g"), oros = $$(".o"), verde = $(".v"), pelo = $(".pelo"), escena = $(".escena");
const quieta = matchMedia("(prefers-reduced-motion:reduce)");

let C, F, cw, ch, x0, y0, h, v, azar, sx, sy;           // medidas y campo
let mx = 0, my = 0, px = -1, py = -1, mirarX = 0, mirarY = 0, giroX = 0, giroY = 0;
let grave = 0, medio = 0, agudo = 0, bandas = [], cuadro = 0, ultimo = 0, actividad = 0, corre = false, pausa = quieta.matches;
let parpadeo = 0, proximo = 3000, sueno = 0;

// ---------- Texto rapido: cada capa es un solo bloque, y solo se cambia si es distinto ----------
const lector = new TextDecoder(), VACIO = 32, SALTO = 10;
class Capa {
  constructor(pre) { this.pre = pre; this.antes = ""; }
  abrir(c, f) { this.b = new Uint8Array((c + 1) * f); this.n = 0; this.fin = 0; }
  poner(x, k) { while (this.fin < x) { this.b[this.n++] = VACIO; this.fin++; } this.b[this.n++] = k; this.fin++; }
  bajar() { this.b[this.n++] = SALTO; this.fin = 0; }
  cerrar() {
    while (this.n && this.b[this.n - 1] === SALTO) this.n--;
    const t = lector.decode(this.b.subarray(0, this.n));
    if (t !== this.antes) this.pre.textContent = this.antes = t;
  }
}
const G = grises.map(p => new Capa(p)), O = oros.map(p => new Capa(p)), V = new Capa(verde);
const letra = Uint8Array.from(RAMPA, c => c.charCodeAt(0));

function medir() {
  const W = innerWidth, H = innerHeight, ancha = W / H > 1.05;
  cw = ancha ? Math.max(H / (62 * 1.4), 5) : W / 82;
  ch = cw * 1.4;
  const regla = $(".regla"); regla.style.fontSize = "100px";
  escena.style.fontSize = cw * 1000 / regla.getBoundingClientRect().width + "px";
  escena.style.lineHeight = ch + "px";
  C = Math.ceil(W / cw); F = Math.ceil(H / ch);
  x0 = ancha ? Math.round(Math.max(C * .5, C - LW - 6)) : Math.round((C - LW) / 2);
  if (x0 + LW > C) x0 = Math.max(0, C - LW);
  y0 = ancha ? Math.max(0, F - LH) : Math.min(8, Math.max(0, F - LH));
  h = new Float32Array(C * F); v = new Float32Array(C * F);
  azar = Float32Array.from({length: C * F}, Math.random);
  let t = "";
  for (let y = 0; y < F; y++) { for (let x = 0; x < C; x++) t += piel[y % PN][x % PM]; t += "\n"; }
  pelo.textContent = t;
}

// ---------- El agua ----------
function empujar(x, y, fuerza, radio) {
  const r = Math.ceil(radio * 1.4);
  for (let j = Math.max(1, Math.round(y - r)); j <= Math.min(F - 2, y + r); j++)
    for (let i = Math.max(1, Math.round(x - r * 1.4)); i <= Math.min(C - 2, x + r * 1.4); i++) {
      const a = (i - x) / 1.4, b = j - y;
      v[j * C + i] += fuerza * Math.exp(-(a * a + b * b) / (radio * radio));
    }
}
function onda() {
  for (let j = 1; j < F - 1; j++)
    for (let i = j * C + 1, fin = i + C - 2; i < fin; i++)
      v[i] = (v[i] + .2 * (h[i - 1] + h[i + 1] - 2 * h[i]) + .11 * (h[i - C] + h[i + C] - 2 * h[i])) * .972;
  let energia = 0;
  for (let i = 0; i < h.length; i++) { h[i] = Math.max(-2, Math.min(2, (h[i] + v[i]) * .996)); energia += h[i] * h[i]; }
  return energia / h.length;
}

// ---------- El renglon de abajo ----------
let hasta = 0;
function avisar(texto, dura = 0) {
  const t = performance.now();
  if (t < hasta && !dura) return;
  hasta = t + dura; $(".cuenta").textContent = texto;
}

// ---------- El dibujo ----------
function leer(x, y) {
  const i = Math.floor(x), j = Math.floor(y);
  if (i < 0 || j < 0 || i >= LW - 1 || j >= LH - 1) return 0;
  const a = x - i, b = y - j, k = j * LW + i;
  return (lum[k] * (1 - a) + lum[k + 1] * a) * (1 - b) + (lum[k + LW] * (1 - a) + lum[k + LW + 1] * a) * b;
}
function dibujar(t) {
  for (const c of [...G, ...O, V]) c.abrir(C, F);
  // La cabeza gira hacia el mouse; el lomo queda quieto.
  giroX += (mirarX - giroX) * .09; giroY += (mirarY - giroY) * .09;
  const abierto = 1 - Math.max(sueno, parpadeo), pupila = .35 + grave * 1.5;
  const verdes = new Map();
  if (abierto > .2) for (const [ox, oy] of ojos) {
    const cabeza = 1 - oy / LH, cx = Math.round(x0 + ox + giroX * 2.6 * cabeza + mirarX * .8), cy = Math.round(y0 + oy + giroY * 1.3 * cabeza + mirarY * .5);
    for (let a = -1; a <= 1; a++) if (Math.abs(a) <= pupila) verdes.set(cy * C + cx + a, a ? 43 : pupila > .8 ? 64 : 35);
  }
  const respira = Math.sin(t / 830) * .07 * (1 - sueno), base = F - 1;
  for (let y = 0; y < F; y++) {
    const cabeza = Math.max(0, 1 - (y - y0) / LH), gy = giroY * 1.3 * cabeza, gx = giroX * 2.6 * cabeza;
    const franja = 1 + respira * Math.cos((y - y0) / 9) + grave * .15;
    for (let x = 0; x < C; x++) {
      const k = y * C + x;
      if (verdes.has(k)) { V.poner(x, verdes.get(k)); continue; }
      const alto = h[k], izq = x ? h[k - 1] : alto, der = x < C - 1 ? h[k + 1] : alto;
      const arr = y ? h[k - C] : alto, aba = y < F - 1 ? h[k + C] : alto;
      const dx = der - izq, dy = aba - arr;
      const L0 = leer(x - x0 - gx + Math.max(-3, Math.min(3, dx * 4.5)), y - y0 - gy + Math.max(-2, Math.min(2, dy * 3)));
      if (L0 > .02) {
        // La pendiente de la ola refleja la luz, como en el agua.
        const L = Math.min(1, Math.max(0, L0 ** .86 * franja + (dx + dy) * .22 * (.3 + L0)));
        const chispa = agudo > .12 && azar[(k + cuadro * 7) % azar.length] < agudo * .07 ? .3 : 0;
        const g = Math.round(Math.min(1, Math.max(0, L + chispa + (azar[k] - .5) * .075)) * 9);
        if (g) G[Math.min(4, Math.floor((L + chispa) * 5.2))].poner(x, letra[g]);
        continue;
      }
      // Abajo del pelaje hay un chip: aparece donde pasa la ola y donde suena cada frecuencia.
      const barra = bandas.length ? bandas[Math.min(bandas.length - 1, Math.floor(x / C * bandas.length))] * F * .3 : 0;
      const sube = base - y < barra ? .25 + .7 * (1 - (base - y) / barra) : 0;
      const e = Math.max(Math.abs(alto) * .55 + (Math.abs(dx) + Math.abs(dy)) * 1.5, sube);
      if (e > .2) { const c = chip[y % PN].charCodeAt(x % PM); if (c !== VACIO) O[e > .8 ? 2 : e > .42 ? 1 : 0].poner(x, c); }
    }
    for (const c of G) c.bajar(); for (const c of O) c.bajar(); V.bajar();
  }
  for (const c of [...G, ...O, V]) c.cerrar();
}

// ---------- El sonido: lo inventa la pagina. Solo escucha afuera si alguien toca el boton ----------
let ac, salida, mezcla, oido, muestra, filtro, eco, ruido, paso = 0, siguiente = 0, cola = [], reloj, mudo = false, cancion, oreja, pidiendo = false, techo = .3;
const TIEMPO = .27, ACORDES = [0, -4, 3, -2];
const hz = n => 110 * 2 ** (n / 12);

// La melodia la calcula el circuito de contador.zarpa: cuantos unos tiene el numero de cada paso.
function contar(numero) {
  const w = [0, 1, 2, 3, 4].map(i => numero >> i & 1);
  for (const [s, a, b] of piezas) w.push(s === "&" ? w[a] & w[b] : s === "|" ? w[a] | w[b] : s === "^" ? w[a] ^ w[b] : w[a] & (1 - w[b]));
  return salidas.map(i => w[i]);
}
function prender() {
  if (ac) return;
  ac = new AudioContext();
  salida = ac.createGain(); salida.gain.value = mudo ? 0 : .95;
  const freno = ac.createDynamicsCompressor();
  oido = ac.createAnalyser(); oido.fftSize = 2048; oido.smoothingTimeConstant = .72;
  muestra = new Uint8Array(oido.frequencyBinCount);
  // Lo que entra por el microfono va directo al analizador y nunca a los parlantes: asi no acopla.
  mezcla = ac.createGain(); mezcla.connect(oido); mezcla.connect(freno); freno.connect(salida);
  filtro = ac.createBiquadFilter(); filtro.frequency.value = 2400;
  eco = ac.createDelay(1); eco.delayTime.value = TIEMPO * 1.5;
  const vuelta = ac.createGain(); vuelta.gain.value = .38;
  filtro.connect(mezcla); filtro.connect(eco); eco.connect(vuelta); vuelta.connect(eco); vuelta.connect(mezcla); salida.connect(ac.destination);
  ruido = ac.createBuffer(1, ac.sampleRate * .1, ac.sampleRate);
  ruido.getChannelData(0).forEach((_, i, d) => d[i] = Math.random() * 2 - 1);
  siguiente = ac.currentTime + .08;
  reloj = setInterval(agendar, 60);
  document.body.classList.add("suena");
}
function voz(tipo, f, t, dura, fuerza, lado = 0) {
  const o = ac.createOscillator(), g = ac.createGain(), p = ac.createStereoPanner();
  o.type = tipo; o.frequency.value = f; p.pan.value = Math.max(-.8, Math.min(.8, lado));
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(fuerza, t + .008); g.gain.exponentialRampToValueAtTime(.0004, t + dura);
  o.connect(g).connect(p).connect(filtro); o.start(t); o.stop(t + dura + .02);
}
function campana(n, t, fuerza, lado) { voz("triangle", hz(n), t, 1.1, fuerza, lado); voz("sine", hz(n) * 2.004, t, .5, fuerza * .4, -lado); }
function golpe(t, fuerza) {
  const s = ac.createBufferSource(), g = ac.createGain(), f = ac.createBiquadFilter();
  s.buffer = ruido; f.type = "highpass"; f.frequency.value = 6500;
  g.gain.setValueAtTime(fuerza, t); g.gain.exponentialRampToValueAtTime(.0004, t + .06);
  s.connect(f).connect(g).connect(mezcla); s.start(t);
}
function agendar() {
  if (cancion || oreja || pidiendo || ac.state !== "running") { siguiente = Math.max(siguiente, ac.currentTime + .05); return; }
  if (siguiente < ac.currentTime) siguiente = ac.currentTime + .02;
  while (siguiente < ac.currentTime + .16) {
    // El lugar del mouse cambia los bits que entran al chip, asi que tambien compone.
    const n = (paso ^ Math.floor((mirarX + 1) * 15.99)) & 31, bits = contar(n), unos = bits[0] + 2 * bits[1] + 4 * bits[2];
    const acorde = ACORDES[(paso >> 4) % 4], t = siguiente;
    if (paso % 8 === 0) { voz("sine", hz(acorde - 12), t, 1.6, .5); voz("triangle", hz(acorde), t, .7, .12); cola.push([t, "bajo"]); }
    if (bits[0] || paso % 4 === 0) { campana(notas[unos] + 12 + (paso & 32 ? 12 : 0), t, .17, mirarX * .5); cola.push([t, "nota", unos, n]); }
    if (paso % 2 && bits[1]) { golpe(t, .11); cola.push([t, "chispa"]); }
    paso++; siguiente += TIEMPO;
  }
}
function escuchar() {
  if (!ac || ac.state !== "running") { grave *= .9; medio *= .9; agudo *= .9; bandas = bandas.map(b => b * .9); return; }
  oido.getByteFrequencyData(muestra);
  const N = 40, nuevas = [];
  for (let i = 0; i < N; i++) {
    const a = Math.floor(2 * 300 ** (i / N)), b = Math.max(a + 1, Math.floor(2 * 300 ** ((i + 1) / N)));
    let s = 0; for (let k = a; k < b; k++) s += muestra[k];
    nuevas.push(Math.max(0, s / (b - a) / 255 - .22) * 1.25);
  }
  // Un microfono puede sonar muy bajo: se mide contra lo mas fuerte que entro hace poco.
  if (oreja) { techo = Math.max(.12, techo * .997, ...nuevas); for (let i = 0; i < N; i++) nuevas[i] *= .8 / techo; }
  bandas = nuevas.map((n, i) => { const a = bandas[i] || 0; return n > a ? a + (n - a) * .5 : a * .9 + n * .1; });
  const media = (a, b) => bandas.slice(a, b).reduce((s, x) => s + x, 0) / (b - a);
  const antes = grave;
  grave += (media(0, 11) - grave) * .35; medio += (media(11, 27) - medio) * .35; agudo += (media(27, N) - agudo) * .4;
  // Con una cancion propia no hay partitura: se empuja el agua cuando sube el volumen.
  if ((cancion || oreja) && grave - antes > .018 && cuadro % 4 === 0) empujar(x0 + LW * .42, y0 + LH * .72, Math.min(.5, (grave - antes) * 14), 6);
  if ((cancion || oreja) && agudo > .2 && cuadro % 9 === 0) empujar(Math.random() * C, Math.random() * F, .25, 2);
  while (cola.length && cola[0][0] <= ac.currentTime) {
    const [, tipo, unos, n] = cola.shift();
    if (tipo === "chispa") agudo = Math.min(.6, agudo + .35);
    if (tipo === "bajo") empujar(x0 + LW * .42, y0 + LH * .72, .42, 7);
    if (tipo === "nota") {
      empujar(C * (.08 + .17 * unos), F * (.2 + .6 * (n / 31)), .34, 2.6);
      avisar(n.toString(2).padStart(5, "0") + " > [chip] > " + unos);
    }
  }
}
function tocar(x, y) {
  // Las filas de la pantalla son cuerdas: arriba agudas, abajo graves.
  const k = Math.floor((1 - y / innerHeight) * 12), n = notas[k % 5] + 12 * Math.floor(k / 5);
  if (ac && !cancion && !oreja) campana(n + 12, ac.currentTime, .22, x / innerWidth * 2 - 1);
  empujar(x / cw, y / ch, .9, 3);
  return k;
}

// ---------- El ciclo: 30 cuadros por segundo, y cuando no pasa nada se apaga ----------
function ciclo(t) {
  if (!corre) return;
  requestAnimationFrame(ciclo);
  if (t - ultimo < 31) return;
  const demora = t - ultimo; ultimo = t; cuadro++;
  escuchar();
  const energia = onda(), sonando = ac && ac.state === "running" && (oreja ? medio + grave > .05 : !mudo);
  if (t > proximo) parpadeo = t - proximo < 130 ? 1 : (proximo = t + 2500 + Math.random() * 4000, 0);
  sueno = Math.max(0, Math.min(1, (t - actividad - 20000) / 1500)) * (sonando ? 0 : 1);
  dibujar(t);
  if (sueno === 1 && energia < 1e-5 && demora < 1000) corre = false;
}
function despertar() {
  actividad = performance.now();
  if (corre || pausa || document.hidden) return;
  corre = true; ultimo = 0; requestAnimationFrame(ciclo);
}

// ---------- Mouse, dedo y teclado ----------
let cuerda = -1, apretado = false;
addEventListener("pointermove", e => {
  const x = e.clientX / cw, y = e.clientY / ch;
  mirarX = Math.max(-1, Math.min(1, (e.clientX / innerWidth - (x0 + LW / 2) / C) * 1.8));
  mirarY = Math.max(-1, Math.min(1, (y - y0 - 24) / 30));
  if (filtro) filtro.frequency.setTargetAtTime(500 * 14 ** (1 - e.clientY / innerHeight), ac.currentTime, .08);
  if (px >= 0 && !pausa) {
    const d = Math.hypot(x - px, (y - py) * 1.4), pasos = Math.min(12, Math.ceil(d / 2));
    for (let i = 1; i <= pasos; i++) empujar(px + (x - px) * i / pasos, py + (y - py) * i / pasos, Math.min(.3, .05 + d * .012), 1.8);
  }
  px = x; py = y;
  if (apretado) { const k = Math.floor((1 - e.clientY / innerHeight) * 12); if (k !== cuerda) cuerda = tocar(e.clientX, e.clientY); }
  despertar();
}, {passive: true});
addEventListener("pointerdown", e => {
  if (pausa || e.target.closest("a,label,input,button")) return;
  prender(); apretado = true; px = -1; cuerda = tocar(e.clientX, e.clientY); despertar();
});
for (const fin of ["pointerup", "pointercancel", "blur"]) addEventListener(fin, () => { apretado = false; });
addEventListener("keydown", e => {
  const k = "asdfghjkl".indexOf(e.key.toLowerCase());
  if (pausa || k < 0 || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
  prender(); tocar(innerWidth * (k + 1) / 10, innerHeight * (1 - (k + 1.5) / 12)); despertar();
});

// ---------- Controles ----------
$("#mudo").addEventListener("change", e => {
  mudo = e.target.checked;
  if (ac) salida.gain.setTargetAtTime(mudo ? 0 : .95, ac.currentTime, .03);
});
function pausar(si) {
  pausa = si; $("#quieto").checked = si;
  if (si) { if (oreja) callar(); corre = false; ac?.suspend(); audio.pause(); } else { ac?.resume(); if (cancion) audio.play().catch(volverAlChip); despertar(); }
}
$("#quieto").addEventListener("change", e => pausar(e.target.checked));
const audio = new Audio(), boton = $("#cancion+label"), propia = boton.textContent;
let fuente;
function volverAlChip() {
  audio.pause(); URL.revokeObjectURL(cancion); cancion = null; cola = [];
  boton.textContent = propia; $("#cancion").value = "";
}
function ponerCancion(archivo) {
  if (!archivo) return;
  if (cancion) volverAlChip();
  if (oreja) callar();
  prender();
  if (!fuente) { fuente = ac.createMediaElementSource(audio); fuente.connect(mezcla); }
  pausar(false);
  audio.src = cancion = URL.createObjectURL(archivo); audio.loop = true; cola = [];
  audio.play().then(() => { avisar(""); boton.textContent = boton.dataset.volver; }, () => { volverAlChip(); avisar(boton.dataset.error, 6000); });
}
boton.addEventListener("click", e => { if (cancion) { e.preventDefault(); volverAlChip(); } });
$("#cancion").addEventListener("change", e => ponerCancion(e.target.files[0]));

// ---------- Escuchar afuera: es opcional, pide permiso al tocar el boton y no graba ----------
const mic = $("#mic"), compu = $("#compu"), nombres = new Map([mic, compu].map(b => [b, b.textContent]));
const medios = navigator.mediaDevices;
mic.hidden = !medios?.getUserMedia;
// Solo Chrome y Edge de escritorio pueden compartir el sonido de la compu.
compu.hidden = !(medios?.getDisplayMedia && navigator.userAgentData && !navigator.userAgentData.mobile);
function callar(motivo) {
  oreja?.nodo.disconnect(); oreja?.flujo.getTracks().forEach(p => { p.onended = null; p.stop(); });
  oreja = null; cola = []; for (const [b, t] of nombres) b.textContent = t;
  hasta = 0; avisar(motivo || "", motivo ? 7000 : 0);
}
async function escucharAfuera(boton, pedir) {
  if (oreja) { const mismo = oreja.boton === boton; callar(); if (mismo) return; }
  prender();
  let flujo;
  pidiendo = true;
  try { flujo = await pedir(); } catch { callar(mic.dataset.no); return; } finally { pidiendo = false; }
  // De la pantalla no se usa nada: la imagen queda apagada y solo se analiza el sonido.
  flujo.getVideoTracks().forEach(p => { p.enabled = false; });
  if (!flujo.getAudioTracks().length) { flujo.getTracks().forEach(p => p.stop()); callar(compu.dataset.mudo); return; }
  if (cancion) volverAlChip();
  pausar(false);
  const nodo = ac.createMediaStreamSource(new MediaStream(flujo.getAudioTracks()));
  nodo.connect(oido); techo = .3; oreja = {nodo, flujo, boton};
  flujo.getTracks().forEach(p => { p.onended = () => callar(); });
  boton.textContent = mic.dataset.parar; avisar(mic.dataset.si, Infinity);
}
mic.addEventListener("click", () => escucharAfuera(mic, () =>
  medios.getUserMedia({audio: {echoCancellation: false, noiseSuppression: false, autoGainControl: true}})));
compu.addEventListener("click", () => escucharAfuera(compu, () =>
  medios.getDisplayMedia({video: {displaySurface: "monitor", frameRate: 1}, audio: {suppressLocalAudioPlayback: false}, systemAudio: "include", selfBrowserSurface: "exclude"})));

addEventListener("dragover", e => e.preventDefault());
addEventListener("drop", e => { e.preventDefault(); ponerCancion(e.dataTransfer.files[0]); });
document.addEventListener("visibilitychange", () => {
  if (document.hidden) { corre = false; if (!cancion && !oreja) ac?.suspend(); } else if (!pausa) { ac?.resume(); despertar(); }
});
addEventListener("resize", () => { medir(); dibujar(0); despertar(); });

document.body.classList.add("vivo");
medir(); dibujar(0); $("#quieto").checked = pausa;
if (!pausa) { empujar(x0 + LW * .4, y0 + LH * .4, .8, 4); despertar(); }
