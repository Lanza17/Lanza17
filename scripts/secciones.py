"""Las secciones del perfil: un panel ancho y uno de celular por idioma.

Todo es texto. Las barras estan a escala y las cifras de las redes salen de red.py.
"""
import html
import re
from pathlib import Path
from textwrap import wrap

import leopardo
import red
import sello
from lienzo import FONDO_CSS, FONT, PALETTES, SUAVE, chip, pelaje, shade, tiles, words

BG = PALETTES["dark"]["bg"]
GIF = 1209186  # bytes de assets/ascii-hero.gif
AHORA = len(leopardo.standalone())
SITIO = 4068  # bytes del leopardo en el sitio: leo_b en sitio/construir.py
PESOS = [round(b / 1000) for b in (GIF, AHORA, SITIO)]  # KB: GIF original, SVG del perfil, HTML del sitio
CORREO = "agus.lanza.tae@gmail.com"

COPY = {
    "en": dict(
        peso=dict(h="How much does this leopard weigh?", filas=["Original GIF", "This profile, SVG", "My site, HTML"],
                  pie=f"{GIF // SITIO} times lighter on my site, {GIF // AHORA} here. Same 120\xd760 portrait: one byte per character, and the light comes from the characters themselves."),
        metodo=dict(h="First the number, then the agent.",
                    p="An agent can ship a lot in very little time. My job is to make that useful, and to be able to prove it.",
                    pasos=[("Define", "What has to improve, and the number that will tell."), ("Direct", "Agents build. I review it all and drop what fails."),
                           ("Measure", "The same test, before and after."), ("Publish", "The result, and also what did not improve.")]),
        preguntas=dict(h="Three questions before you trust an agent.",
                       filas=[("Which number has to move?", "If nobody knows before the start, someone's opinion decides at the end."),
                              ("Who can say no?", "An agent always ships something. You need a person who can turn it down."),
                              ("How do you roll it back?", "Decide before you publish, while nobody is in a hurry.")]),
        estado=dict(h="Stateless by design.",
                    p="If everything goes through one center, the center is the target. I take the most connected node out of each network and count the pairs that can still talk.",
                    redes=["With a state", "Stateless"], pares="pairs still talk", pie="No center. No permission."),
        silicio=dict(h="A chip made of letters.",
                     p="It adds three bits with 5 gates. It cannot be done with 4: the proof is in the repo, and anyone can check it.",
                     pie="On my site you can switch it on."),
        contacto=dict(h=["Which one had", "no answer?"], p="That is usually a good place to start. Two lines are enough.",
                      datos=["Agust\xedn Lanza", "Remote, from Patagonia, Argentina", "Also making Meta Racing, a VR game"])),
    "es": dict(
        peso=dict(h="\xbfCu\xe1nto pesa este leopardo?", filas=["GIF original", "Este perfil, SVG", "Mi sitio, HTML"],
                  pie=f"{GIF // SITIO} veces menos en mi sitio y {GIF // AHORA} ac\xe1. El mismo retrato de 120\xd760: un byte por letra, y la luz sale de las propias letras."),
        metodo=dict(h="Primero el n\xfamero, despu\xe9s el agente.",
                    p="Un agente puede entregar mucho en poco tiempo. Mi trabajo es que eso sirva, y poder demostrarlo.",
                    pasos=[("Defino", "Qu\xe9 tiene que mejorar y con qu\xe9 n\xfamero se va a saber."), ("Dirijo", "Los agentes hacen. Reviso todo y descarto lo que falla."),
                           ("Mido", "La misma prueba, antes y despu\xe9s."), ("Publico", "El resultado, y tambi\xe9n lo que no mejor\xf3.")]),
        preguntas=dict(h="Tres preguntas antes de confiar en un agente.",
                       filas=[("\xbfQu\xe9 n\xfamero se tiene que mover?", "Si nadie lo sabe antes de empezar, al final decide la opini\xf3n de alguien."),
                              ("\xbfQui\xe9n puede decir que no?", "Un agente siempre entrega algo. Hace falta una persona que pueda rechazarlo."),
                              ("\xbfC\xf3mo se vuelve atr\xe1s?", "Se decide antes de publicar, cuando todav\xeda nadie est\xe1 apurado.")]),
        estado=dict(h="Sin estado, por dise\xf1o.",
                    p="Si todo pasa por un centro, el centro es el blanco. Saco el nodo con m\xe1s conexiones de cada red y cuento los pares que todav\xeda se comunican.",
                    redes=["Con estado", "Sin estado"], pares="pares siguen", pie="Sin centro. Sin pedir permiso."),
        silicio=dict(h="Un chip hecho de letras.",
                     p="Suma tres bits con 5 piezas. Con 4 no se puede: la demostraci\xf3n est\xe1 en el repo y cualquiera la puede revisar.",
                     pie="En mi sitio lo pod\xe9s prender."),
        contacto=dict(h=["\xbfCu\xe1l te qued\xf3", "sin respuesta?"], p="Ese suele ser un buen lugar para empezar. Con dos l\xedneas alcanza.",
                      datos=["Agust\xedn Lanza", "En remoto, desde la Patagonia", "Tambi\xe9n hago Meta Racing, un juego en VR"])),
}


class Panel:
    """Pelaje de fondo, una ventana al chip y textos que apagan lo que tienen detras."""

    def __init__(self, w):
        self.w, self.sombras, self.partes = w, [], []

    def texto(self, x, y, t, size=17, color="t", bold=False):
        ancho = len(t) * size * .6
        self.sombras.append((x - 8, y - size, round(ancho + 16), round(size * 1.45)))
        self.partes.append(words(x, y, t, size, color, bold))

    def parrafo(self, x, y, t, columnas, size=17, color="t", salto=26):
        lineas = wrap(t, columnas, break_on_hyphens=False)
        for i, linea in enumerate(lineas):
            self.texto(x, y + i * salto, linea, size, color)
        return y + len(lineas) * salto

    def svg(self, h, lente, label, css=""):
        w, (x, y, r) = self.w, lente
        p = PALETTES["dark"]
        estilo = "".join(f".{k}{{fill:{p[k]}}}" for k in "tdabm") + FONDO_CSS + css + (
            ".tapa{transform:translateX(100%);animation:tapa 1.8s steps(60)}@keyframes tapa{from{transform:none}}"
            # El chip cruza despacio una sola vez y casi se borra. En pocos pasos, para no cargar el procesador.
            ".lens{opacity:.4;animation:pasa 14s steps(84),nace 5s steps(30),muere 9s 5s steps(54)}@keyframes pasa{from{transform:translate(var(--a))}}@keyframes nace{from{opacity:0}to{opacity:1}}@keyframes muere{from{opacity:1}}") + leopardo.REDUCED
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
                f'aria-label="{html.escape(label)}"><style>{estilo}</style><defs>{SUAVE}'
                f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><circle class="lens" cx="{x}" cy="{y}" r="{r}" fill="url(#g)" style="--a:{-w * .7:.0f}px,{h * .5:.0f}px"/></mask>'
                f'<clipPath id="k"><rect width="{w}" height="{h}" rx="6"/></clipPath></defs>'
                f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{BG}"/>{tiles(pelaje.mosaico(), w, h, "fur")}'
                f'<g mask="url(#m)"><rect width="{w}" height="{h}" fill="{BG}"/>{tiles(chip.mosaico(), w, h, "chip")}</g>'
                f'{shade(self.sombras)}<g font-family="{FONT}">{"".join(self.partes)}</g></g></svg>\n')

    def tira(self, x, y, w, h, dibujo):
        """Se descubre de izquierda a derecha una sola vez; sin animacion queda completa."""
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


PX, PY, SALTO_X, SALTO_Y = 8.4, 15, 10, 4  # tamano de un caracter y distancia entre nodos


def trazo(a, b):
    """Los caracteres de una linea entre dos nodos, sin pisar los nodos."""
    (x0, y0), (x1, y1) = ((n[0] * SALTO_X, n[1] * SALTO_Y) for n in (a, b))
    pasos = max(abs(x1 - x0), abs(y1 - y0))
    dx, dy = x1 - x0, y1 - y0
    c = "-" if not dy else "|" if not dx else "\\" if dx * dy > 0 else "/"
    puntos = {(round(x0 + dx * i / pasos), round(y0 + dy * i / pasos)) for i in range(2, pasos - 1)} if dx and dy else {
        (round(x0 + dx * i / pasos), round(y0 + dy * i / pasos)) for i in range(1, pasos)}
    return {q: c for q in puntos}


def signos(celdas, color, clase=""):
    filas = ["".join(celdas.get((x, y), " ") for x in range(4 * SALTO_X + 1)) for y in range(4 * SALTO_Y + 1)]
    return f'<g class="{f"{color} {clase}".strip()}" font-size="14">{leopardo.renglones(filas, PX, PY, 14)}</g>'


def dibujo(lineas, centrada):
    """La red antes (.antes) y despues (.luego) de perder el nodo central."""
    c = red.CENTRO
    nodo = lambda ns, t="o": {(n[0] * SALTO_X, n[1] * SALTO_Y): t for n in ns}  # noqa: E731
    une = lambda es: {q: t for e in es for q, t in trazo(*e).items() if q not in nodo(red.NODOS)}  # noqa: E731
    caidas = {e for e in lineas if c in e}
    resto = [n for n in red.NODOS if n != c]
    cruz = nodo([c], "x")
    if centrada:
        return (signos(une(caidas), "d", "antes") + signos(nodo(resto), "b", "antes") + signos(nodo(resto, "."), "m", "luego")
                + signos(nodo([c], "@"), "a", "antes") + signos(cruz, "d", "luego"))
    fila = [(i, c[1]) for i in range(red.LADO)]
    directo = une(zip(fila, fila[1:]))
    vuelta = [(0, 2), (1, 2), (1, 1), (2, 1), (3, 1), (3, 2), (4, 2)]
    return (signos(une(lineas - caidas), "d") + signos(une(caidas), "d", "antes") + signos(nodo(resto), "b")
            + signos(directo, "a", "antes") + signos(nodo([c]), "b", "antes")
            + signos(une(zip(vuelta, vuelta[1:])), "a", "luego") + signos(cruz, "d", "luego"))


def sin_estado(c, movil):
    p = Panel(420 if movil else 920)
    x, y = (20, 44) if movil else (40, 72)
    for linea in wrap(c["h"], 20 if movil else 40):
        p.texto(x, y, linea, 30 if movil else 34, "b", True)
        y += 40
    y = p.parrafo(x, y + (8 if movil else 0), c["p"], 37 if movil else 80) + 34
    ancho, alto = round(4 * SALTO_X * PX + PX), 4 * SALTO_Y * PY + 20
    redes = [(red.CON_CENTRO, True, red.CON), (red.SIN_CENTRO, False, red.SIN)]
    for i, ((lineas, centrada, n), titulo) in enumerate(zip(redes, c["redes"])):
        rx = 35 if movil else 40 + i * 494
        p.texto(rx, y, titulo, 19, "a" if not centrada else "t", True)
        p.sombras.append((rx - 6, y + 18, ancho + 12, alto))
        p.partes.append(f'<svg x="{rx}" y="{y + 20}" width="{ancho}" height="{alto}">{dibujo(lineas, centrada)}</svg>')
        p.texto(rx, y + alto + 52, f"{n} / {red.POSIBLES}", 28, "a" if not centrada else "t", True)
        if n < red.POSIBLES:  # el numero cae junto con el centro
            antes = words(rx, y + alto + 52, f"{red.POSIBLES} / {red.POSIBLES}", 28, "t")
            p.partes[-1] = f'<g class="antes">{antes}</g><g class="luego">{p.partes[-1]}</g>'
        p.texto(rx + 172, y + alto + 50, c["pares"], 15, "t")
        if movil:
            y += alto + 106
    y += 10 if movil else alto + 106
    p.texto(x, y, c["pie"], 19 if movil else 22, "b", True)
    # Tres caidas y queda el resultado final, igual que en la imagen fija.
    css = (".antes{opacity:0;animation:cae 5s 3}.luego{animation:queda 5s 3}"
           "@keyframes cae{0%,38%{opacity:1}46%,100%{opacity:0}}@keyframes queda{0%,44%{opacity:0}54%,100%{opacity:1}}")
    return p.svg(y + (28 if movil else 36), (390, 60, 130) if movil else (880, 40, 150), c["h"], css)


def circuito():
    """El dibujo de silicio/sumador.zarpa, tal cual: es el programa, no una ilustracion."""
    fuente = (Path(__file__).resolve().parent.parent / "silicio" / "sumador.zarpa").read_text(encoding="utf-8")
    dibujo = fuente.split("circuito sumador", 1)[1].split("afirma", 1)[0].strip("\n").rstrip()
    return [fila[4:] for fila in dibujo.splitlines()]


def silicio(c, movil):
    p = Panel(420 if movil else 920)
    x, y = (20, 44) if movil else (40, 84)
    for linea in wrap(c["h"], 20):
        p.texto(x, y, linea, 30 if movil else 34, "b", True)
        y += 40 if movil else 44
    y = p.parrafo(x, y + 6, c["p"], 37 if movil else 34) + 16
    p.texto(x, y, c["pie"], 17, "a", True)
    filas = circuito()
    ancho = max(map(len, filas))
    cw, ch = (380 / ancho, 14) if movil else (9, 19)
    # Las piezas van en dorado; los cables y las letras de entrada y salida, en el tono de las lineas.
    pieza = [re.sub(r"\[.\]|(.)", lambda m: " " if m[1] else m[0], f) for f in filas]
    resto = [re.sub(r"\[.\]", "   ", f) for f in filas]
    capas = "".join(f'<g class="{k}" font-size="{cw / .6:.2f}"{n}>{leopardo.renglones(t, cw, ch, 14)}</g>'
                    for t, k, n in ((resto, "m", ""), (pieza, "a", ' font-weight="700"')))
    alto = len(filas) * ch + 6
    dx, dy = (20, y + 30) if movil else (880 - ancho * cw, 58)
    p.tira(dx, dy, round(ancho * cw), alto, capas)
    fin = dy + alto if movil else max(y, dy + alto)
    return p.svg(fin + 34, (390, 60, 130) if movil else (440, 300, 150), c["h"])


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
    p.partes.append(f'<svg x="{sx}" y="{sy}" width="{lado}" height="{lado}" viewBox="0 0 {sello.SIZE} {sello.SIZE}">{sello.body(BG)}</svg>')
    lema = "azoth \xb7 gemini \xb7 orpimentum \xb7 rubedo \xb7 antimonium"
    fin = sy + lado + 26 if movil else 440
    size = 12.5
    p.texto(round((p.w - len(lema) * size * .6) / 2), fin, lema, size, "m")
    css = sello.css(PALETTES["dark"]["b"], PALETTES["dark"]["a"])
    return p.svg(fin + 20, (400, 60, 120) if movil else (60, 420, 150), " ".join(c["h"]), css)


SECCIONES = dict(peso=peso, metodo=metodo, preguntas=preguntas, estado=sin_estado, silicio=silicio, contacto=contacto)


def todas():
    return {f"{n}-{lang}{'-mobile' if m else ''}.svg": f(c[n], m)
            for lang, c in COPY.items() for n, f in SECCIONES.items() for m in (False, True)}
