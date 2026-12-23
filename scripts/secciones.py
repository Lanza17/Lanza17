"""Las secciones del perfil: un panel ancho y uno de celular por idioma.

Todo es texto. Las barras están a escala y el código de Zarpa se lee del archivo real.
"""
import html
import re
from pathlib import Path
from textwrap import wrap

import leopardo
import sello
from lienzo import FONDO_CSS, FONT, PALETTES, SUAVE, chip, pelaje, shade, tiles, words

BG = PALETTES["dark"]["bg"]
PESOS = [1209, 51, 45]  # KB: GIF original, SVG del perfil, HTML del sitio
ZARPA = [("afirma ", "nativa el código fuente es ASCII puro"), ("  exige-ascii", ""),
         ("ataca ", 'nativa cambia "&#241;" por "\\~n"'), ("", ""),
         ("afirma ", "honesta dice su peso real"), ("  exige-peso-real", ""),
         ("ataca ", 'honesta cambia " KB</dd>"'), ("", '  por "0 KB</dd>"')]
CORREO = "agus.lanza.tae@gmail.com"

COPY = {
    "en": dict(
        peso=dict(h="How much does this leopard weigh?", filas=["Original GIF", "This profile, SVG", "My site, HTML"],
                  pie="27 times lighter on my site. Same 120×60 portrait, no JavaScript."),
        metodo=dict(h="First the number, then the agent.",
                    p="An agent can ship a lot in very little time. My job is to make that useful, and to be able to prove it.",
                    pasos=[("Define", "What has to improve, and the number that will tell."), ("Direct", "Agents build. I review it all and drop what fails."),
                           ("Measure", "The same test, before and after."), ("Publish", "The result, and also what did not improve.")]),
        preguntas=dict(h="Three questions before you trust an agent.",
                       filas=[("Which number has to move?", "If nobody knows before the start, someone's opinion decides at the end."),
                              ("Who can say no?", "An agent always ships something. You need a person who can turn it down."),
                              ("How do you roll it back?", "Decide before you publish, while nobody is in a hurry.")]),
        zarpa=dict(h=["A site that", "attacks itself."], p="I wrote it in Zarpa, a small language I made for it. Every promise needs an attack that breaks it. No attack, no compile.",
                   pie="{afirma} promises, {ataca} attacks"),
        contacto=dict(h=["Which one had", "no answer?"], p="That is usually a good place to start. Two lines are enough.",
                      datos=["Agustín Lanza", "Remote, from Patagonia, Argentina", "Also making Meta Racing, a VR game"])),
    "es": dict(
        peso=dict(h="¿Cuánto pesa este leopardo?", filas=["GIF original", "Este perfil, SVG", "Mi sitio, HTML"],
                  pie="27 veces menos en mi sitio. El mismo retrato de 120×60, sin JavaScript."),
        metodo=dict(h="Primero el número, después el agente.",
                    p="Un agente puede entregar mucho en poco tiempo. Mi trabajo es que eso sirva, y poder demostrarlo.",
                    pasos=[("Defino", "Qué tiene que mejorar y con qué número se va a saber."), ("Dirijo", "Los agentes hacen. Reviso todo y descarto lo que falla."),
                           ("Mido", "La misma prueba, antes y después."), ("Publico", "El resultado, y también lo que no mejoró.")]),
        preguntas=dict(h="Tres preguntas antes de confiar en un agente.",
                       filas=[("¿Qué número se tiene que mover?", "Si nadie lo sabe antes de empezar, al final decide la opinión de alguien."),
                              ("¿Quién puede decir que no?", "Un agente siempre entrega algo. Hace falta una persona que pueda rechazarlo."),
                              ("¿Cómo se vuelve atrás?", "Se decide antes de publicar, cuando todavía nadie está apurado.")]),
        zarpa=dict(h=["Un sitio que se", "ataca a sí mismo."], p="Lo escribí en Zarpa, un lenguaje chico que hice para eso. Cada promesa necesita un ataque que la rompa. Sin ataque, no compila.",
                   pie="{afirma} promesas, {ataca} ataques"),
        contacto=dict(h=["¿Cuál te quedó", "sin respuesta?"], p="Ese suele ser un buen lugar para empezar. Con dos líneas alcanza.",
                      datos=["Agustín Lanza", "En remoto, desde la Patagonia", "También hago Meta Racing, un juego en VR"])),
}


class Panel:
    """Pelaje de fondo, una ventana al chip y textos que apagan lo que tienen detrás."""

    def __init__(self, w):
        self.w, self.sombras, self.partes = w, [], []

    def texto(self, x, y, t, size=17, color="t", bold=False):
        ancho = len(t) * size * .6
        self.sombras.append((x - 8, y - size, round(ancho + 16), round(size * 1.45)))
        self.partes.append(words(x, y, t, size, color, bold))

    def parrafo(self, x, y, t, columnas, size=17, color="t", salto=26):
        lineas = wrap(t, columnas)
        for i, linea in enumerate(lineas):
            self.texto(x, y + i * salto, linea, size, color)
        return y + len(lineas) * salto

    def svg(self, h, lente, label, css=""):
        w, (x, y, r) = self.w, lente
        p = PALETTES["dark"]
        estilo = "".join(f".{k}{{fill:{p[k]}}}" for k in "tdabm") + FONDO_CSS + css + (
            ".tapa{transform:translateX(100%);animation:tapa 1.8s steps(60)}@keyframes tapa{from{transform:none}}"
            # El chip cruza despacio una sola vez y casi se borra. En pocos pasos, para no cargar el procesador.
            ".lens{opacity:.4;animation:pasa 14s steps(84)}@keyframes pasa{from{opacity:0;transform:translate(var(--a))}35%{opacity:1}}") + leopardo.REDUCED
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
                f'aria-label="{html.escape(label)}"><style>{estilo}</style><defs>{SUAVE}'
                f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><circle class="lens" cx="{x}" cy="{y}" r="{r}" fill="url(#g)" style="--a:{-w * .7:.0f}px,{h * .5:.0f}px"/></mask>'
                f'<clipPath id="k"><rect width="{w}" height="{h}" rx="6"/></clipPath></defs>'
                f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{BG}"/>{tiles(pelaje.mosaico(), w, h, "fur")}'
                f'<g mask="url(#m)"><rect width="{w}" height="{h}" fill="{BG}"/>{tiles(chip.mosaico(), w, h, "chip")}</g>'
                f'{"".join(shade(*s) for s in self.sombras)}<g font-family="{FONT}">{"".join(self.partes)}</g></g></svg>\n')

    def tira(self, x, y, w, h, dibujo):
        """Se descubre de izquierda a derecha una sola vez; sin animación queda completa."""
        self.sombras.append((x - 8, y - 4, w + 16, h + 8))
        self.partes.append(f'<svg x="{x}" y="{y}" width="{w}" height="{h}">{dibujo}<rect class="tapa" width="100%" height="100%" fill="{BG}"/></svg>')


def peso(c, movil):
    p = Panel(420 if movil else 920)
    x, ancho = (20, 380) if movil else (40, 840)
    if movil:
        y = 44
        for linea in wrap(c["h"], 19):
            p.texto(x, y, linea, 30, "b", True)
            y += 38
        y += 22
    else:
        p.texto(x, 72, c["h"], 34, "b", True)
        y = 138
    n, alto = int(ancho / 9), 3
    for i, (nombre, kb) in enumerate(zip(c["filas"], PESOS)):
        color = "t" if i == 0 else "a"
        cifra, size = f"{kb} KB", 24 if movil else 28
        p.texto(x, y, nombre, 17)
        p.texto(round(x + ancho - len(cifra) * size * .6), y, cifra, size, "b" if i == 0 else "a", True)
        lleno = max(1, round(kb / PESOS[0] * n))
        dibujo = "".join(
            words(0, 13 + j * 13, "#" * lleno, 15, color) + (words(lleno * 9, 13 + j * 13, "." * (n - lleno), 15, "d", False) if lleno < n else "")
            for j in range(alto))
        p.tira(x, y + 14, ancho, alto * 13 + 6, dibujo)
        y += 108 if movil else 100
    y = p.parrafo(x, y + 4, c["pie"], 36 if movil else 80, 17, "t")
    return p.svg(y + 10, (330, 40, 130) if movil else (800, 40, 170), c["h"])


def metodo(c, movil):
    p = Panel(420 if movil else 920)
    if movil:
        y = 44
        for linea in wrap(c["h"], 20):
            p.texto(20, y, linea, 30, "b", True)
            y += 38
        y = p.parrafo(20, y + 8, c["p"], 37) + 30
        for i, (verbo, t) in enumerate(c["pasos"]):
            p.texto(20, y, str(i + 1), 24, "a", True)
            p.texto(60, y, verbo, 24, "b", True)
            y = p.parrafo(60, y + 30, t, 33) + 26
        return p.svg(y - 16, (380, 560, 150), c["h"])
    p.texto(40, 72, c["h"], 34, "b", True)
    p.parrafo(40, 112, c["p"], 72)
    pista = "".join(words(i * 216, 20, str(i + 1), 26, "a") + words(i * 216 + 27, 18, "=" * 18 + (">" if i < 3 else "|"), 15, "d", False) for i in range(4))
    p.tira(40, 176, 846, 28, pista)
    for i, (verbo, t) in enumerate(c["pasos"]):
        p.texto(40 + i * 216, 242, verbo, 24, "b", True)
        p.parrafo(40 + i * 216, 274, t, 20, 16, "t", 24)
    return p.svg(376, (860, 70, 170), c["h"])


def preguntas(c, movil):
    p = Panel(420 if movil else 920)
    y = 44 if movil else 72
    for linea in wrap(c["h"], 20 if movil else 60):
        p.texto(20 if movil else 40, y, linea, 30 if movil else 31, "b", True)
        y += 38
    y += 14
    for i, (q, r) in enumerate(c["filas"]):
        x, n = (20, 42) if movil else (40, 93)
        p.partes.append(words(x, y, "-" * n, 15, "d", False))
        if movil:
            y += 38
            for linea in wrap(q, 28):
                p.texto(x, y, linea, 21, "a", True)
                y += 28
            y = p.parrafo(x, y + 4, r, 37) + 12
        else:
            p.texto(x, y + 44, q, 19, "a", True)
            p.parrafo(430, y + 32, r, 44)
            y += 92
    return p.svg(y + 4, (400, 40, 130) if movil else (890, 20, 130), c["h"])


def codigo(p, x, y, size, salto):
    for i, (clave, resto) in enumerate(ZARPA):
        color = "a" if clave.startswith("ataca") else "b"
        if clave:
            q = clave.lstrip()
            p.texto(round(x + (len(clave) - len(q)) * size * .6, 1), y + i * salto, q.rstrip(), size, color, True)
        if resto:
            q = resto.lstrip()
            p.texto(round(x + (len(clave) + len(resto) - len(q)) * size * .6, 1), y + i * salto, q, size, "t")


def zarpa(c, movil):
    p = Panel(420 if movil else 920)
    x, y = (20, 44) if movil else (40, 72)
    for linea in c["h"]:
        p.texto(x, y, linea, 30 if movil else 34, "b", True)
        y += 42
    y = p.parrafo(x, y + 10, c["p"], 37 if movil else 35)
    if movil:
        codigo(p, 20, y + 28, 14, 25)
        p.texto(20, y + 258, c["pie"].format(**CUENTA), 17, "a", True)
        return p.svg(y + 284, (390, 60, 130), " ".join(c["h"]))
    p.texto(x, y + 28, c["pie"].format(**CUENTA), 17, "a", True)
    codigo(p, 474, 100, 15, 32)
    return p.svg(380, (440, 380, 150), " ".join(c["h"]))


def contacto(c, movil):
    p = Panel(420 if movil else 920)
    x, y = (20, 44) if movil else (40, 84)
    for linea in c["h"]:
        p.texto(x, y, linea, 30 if movil else 38, "b", True)
        y += 40 if movil else 46
    y = p.parrafo(x, y + 8, c["p"], 37 if movil else 40) + 24
    p.texto(x, y, CORREO, 24, "a", True)
    y += 44
    for d in c["datos"]:
        p.texto(x, y, d, 15.5 if movil else 16, "t")
        y += 25
    lado, sx, sy = (320, 50, y + 4) if movil else (360, 524, 36)
    p.sombras.append((sx + 10, sy + 10, lado - 20, lado - 20))
    p.partes.append(f'<svg x="{sx}" y="{sy}" width="{lado}" height="{lado}" viewBox="0 0 {sello.SIZE} {sello.SIZE}">{sello.body()}</svg>')
    lema = "azoth · gemini · orpimentum · rubedo · antimonium"
    fin = sy + lado + 26 if movil else 440
    size = 12.5
    p.texto(round((p.w - len(lema) * size * .6) / 2), fin, lema, size, "m")
    # El sello también se duerme: ocho vueltas y queda quieto.
    css = sello.css(BG, PALETTES["dark"]["b"], PALETTES["dark"]["a"]).replace("infinite", "8")
    return p.svg(fin + 20, (400, 60, 120) if movil else (60, 420, 150), " ".join(c["h"]), css)


SECCIONES = dict(peso=peso, metodo=metodo, preguntas=preguntas, zarpa=zarpa, contacto=contacto)


FUENTE = (Path(__file__).resolve().parent.parent / "sitio" / "sitio.zarpa").read_text(encoding="utf-8")
CUENTA = {k: len(re.findall(rf"^{k} ", FUENTE, re.M)) for k in ("afirma", "ataca")}


def comprobar():
    """El fragmento de Zarpa que se muestra tiene que existir en el programa real."""
    fuente = re.sub(r"\s+", " ", FUENTE.replace("codigo", "código"))
    for trozo in re.sub(r"\s+", " ", "\n".join(a + b for a, b in ZARPA)).split(" afirma "):
        if trozo.strip().removeprefix("afirma ") not in fuente:
            raise SystemExit("El código de ejemplo ya no coincide con sitio.zarpa.")


def todas():
    comprobar()
    return {f"{n}-{lang}{'-mobile' if m else ''}.svg": f(c[n], m)
            for lang, c in COPY.items() for n, f in SECCIONES.items() for m in (False, True)}
