"""Lo que reacciona dentro del README, sin JavaScript.

GitHub no deja pasar scripts ni el mouse, pero si <picture> con cualquier consulta
de medios y <details>. Con eso el navegador elige que dibujo mostrar segun la
ventana, la pantalla y el puntero, y un clic abre una nota.
"""
import html

import numpy as np

import leopardo
from lienzo import FONT, PALETTES, words

P = PALETTES["dark"]
BG, CW, CH = P["bg"], 5, 7
# Desde que ancho de ventana se usa cada mirada. Los dos primeros son de celular.
ANCHOS = [0, 390, 600, 740, 860, 980, 1100, 1220, 1340, 1460, 1600, 1800, 2100]
NOTAS = [("A3", (220.0,)), ("C4", (261.63,)), ("E4", (329.63,)), ("Am", (220.0, 261.63, 329.63))]

COPY = {
    "en": dict(ojos="Drag the edge of this window.", ojos_movil="Turn your phone.",
               sonido="This one plays in silence.", abrir="[ Open it with sound ]",
               espejo=dict(puntero="POINTER", tema="THEME", nitidez="PIXELS", color="COLOR", forma="WINDOW", ritmo="MOTION"),
               valores=dict(mouse="MOUSE", dedo="TOUCH", dark="DARK", light="LIGHT", wide="WIDE", tall="TALL", si="ON", no="OFF"),
               nada="WON'T TELL"),
    "es": dict(ojos="Mov\xe9 el borde de esta ventana.", ojos_movil="Gir\xe1 el tel\xe9fono.",
               sonido="Ac\xe1 suena en silencio.", abrir="[ Abrilo con sonido ]",
               espejo=dict(puntero="PUNTERO", tema="TEMA", nitidez="PIXELES", color="COLOR", forma="VENTANA", ritmo="ANIMACION"),
               valores=dict(mouse="MOUSE", dedo="DEDO", dark="OSCURO", light="CLARO", wide="ANCHA", tall="ALTA", si="SI", no="NO"),
               nada="NO TE DICE"),
}
# Cada celda: las consultas de medios se prueban en orden y gana la primera que se cumple.
CELDAS = dict(
    puntero=[("(pointer: coarse)", "dedo"), ("(pointer: fine)", "mouse")],
    tema=[("(prefers-color-scheme: light)", "light"), ("(prefers-color-scheme: dark)", "dark")],
    nitidez=[("(min-resolution: 2.9dppx)", "3x"), ("(min-resolution: 1.9dppx)", "2x"), ("(min-resolution: 1.2dppx)", "1.5x"), ("(max-resolution: 1.19dppx)", "1x")],
    color=[("(dynamic-range: high)", "HDR"), ("(color-gamut: p3)", "P3"), ("(color-gamut: srgb)", "sRGB")],
    forma=[("(orientation: portrait)", "tall"), ("(orientation: landscape)", "wide")],
    ritmo=[("(prefers-reduced-motion: reduce)", "no"), ("(prefers-reduced-motion: no-preference)", "si")],
)


def hoja(w, h, body, label, css=""):
    estilo = "".join(f".{k}{{fill:{P[k]}}}" for k in "tdabm") + leopardo.LETRA + ".le{fill:#4ade80}.leo{fill:#f0faff}" + css + leopardo.REDUCED
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">'
            f'<style>{estilo}</style><rect width="{w}" height="{h}" rx="6" fill="{BG}"/><g font-family="{FONT}">{body}</g></svg>\n')


def ojos(mirada, w, h):
    """Dos ojos de leopardo en ASCII. mirada va de -1, izquierda, a 1, derecha."""
    cols, rows = w // CW, h // CH
    x, y = np.meshgrid((np.arange(cols) + .5) * CW, (np.arange(rows) + .5) * CH)
    rng = np.random.default_rng(17)
    grano = rng.random((rows, cols))
    piel, iris = np.zeros_like(x), np.zeros_like(x)
    a, b, sep = w * .155, h * .36, w * .235
    for lado in (-1, 1):
        u, v = x - w / 2 - lado * sep, y - h / 2
        v = v + lado * u * .16  # los lagrimales apuntan hacia abajo
        borde = b * (1 - np.clip(np.abs(u) / a, 0, 1) ** 2.2)
        dentro = (np.abs(v) < borde) & (np.abs(u) < a)
        r0 = b * .92
        du, dv = u - mirada * (a - r0 * .62), v
        r = np.hypot(du, dv) / r0
        fibras = .62 + .3 * np.cos(np.arctan2(dv, du) * 26) * (r > .45)
        disco = np.clip(1.15 - .55 * r, 0, 1) * fibras * (r < 1) * (r > .36)
        brillo = np.hypot(du + r0 * .3, dv + r0 * .34) < r0 * .13
        iris = np.maximum(iris, np.where(dentro, np.where(brillo, 1, disco), 0))
        fuera = np.hypot(u / (a * 1.32), v / (b * 1.6))
        linea = np.exp(-((np.abs(v) - borde - 7) / 5.5) ** 2) * (np.abs(u) < a * 1.12)
        pelo = np.clip(1.25 - fuera, 0, 1) * (.35 + .5 * (np.sin((u * lado + np.abs(v) * 1.7) / 9 + 4 * np.sin(v / 17)) > .1)) * .8
        piel = np.maximum(piel, np.where(dentro, .1 * (r > 1.02), np.maximum(linea, pelo)))
    n = len(leopardo.RAMP) - 1
    glifo = lambda m: np.rint(np.clip(m + (grano - .5) * .1, 0, 1) * n).astype(int)  # noqa: E731
    return (f"<defs>{leopardo.LUZ}</defs>" f'<g class="leo" filter="url(#z)">{leopardo.dibujar(glifo(piel), (piel > .06) & (iris <= 0))}</g>'
            f'<g class="leo"><g class="le">{leopardo.dibujar(glifo(iris), iris > .02)}</g></g>')


def mirada(i, c):
    movil = i < 2
    w, h, alto = (420, 230, 180) if movil else (920, 330, 270)
    k = (0, .8)[i] if movil else -1 + 2 * (i - 2) / (len(ANCHOS) - 3)
    texto = c["ojos_movil"] if movil else c["ojos"]
    size = 22 if movil else 24
    return hoja(w, h, ojos(k, w, alto) + words(round((w - len(texto) * size * .6) / 2), h - 24, texto, size, "b"), texto)


def celda(titulo, valor):
    """Se ve a un tercio del ancho, tambien en el celular: por eso la letra es grande."""
    return hoja(300, 120, words(20, 42, titulo, 24, "m", False) + words(20, 92, valor, 42, "a"), f"{titulo}: {valor}")


def onda(hz, w=920, h=180):
    """La suma de las notas, dibujada a escala: una columna son 0,1 milisegundos."""
    cw, ch = 8, 12
    cols, filas = w // cw, h // ch
    largo = cols * 2
    t = np.arange(largo) * 1e-4
    y = sum(np.sin(2 * np.pi * f * t) for f in hz) / len(hz)
    alto = (filas - 1) / 2
    pos = alto - y * alto * .92
    lienzo = [[" "] * largo for _ in range(filas)]
    for x in range(largo):
        c, previo = int(round(pos[x])), int(round(pos[x - 1])) if x else int(round(pos[0]))
        for q in range(min(c, previo), max(c, previo) + 1):
            lienzo[q][x] = "|"
        lienzo[c][x] = "#" if abs(y[x]) > .75 else "*" if abs(y[x]) > .35 else "+"
    texto = leopardo.renglones(["".join(f) for f in lienzo], cw, ch, 11)
    css = f".va{{animation:va 9s steps({cols})}}@keyframes va{{from{{transform:translateX(-{cols * cw}px)}}}}"
    return hoja(w, h, f'<g class="va a" font-size="13">{texto}</g>', " + ".join(f"{f:g} Hz" for f in hz), css)


def tecla(nombre, hz):
    texto = " + ".join(f"{f:.0f}" for f in hz) + " Hz"
    return hoja(920, 84, words(28, 57, "[+]", 40, "d") + words(130, 57, nombre, 40, "b") + words(230, 57, texto, 34, "a", False), f"{nombre}, {texto}")


def espectro(cols, filas, cuadros=16):
    """Cuadros de un analizador: la, do, mi, y el acorde, cada nota con sus armonicos y su caida."""
    eje = np.geomspace(110, 3520, cols)
    out = []
    for q in range(cuadros):
        nota, paso = divmod(q, cuadros // len(NOTAS))
        nivel = np.zeros(cols)
        for hz in NOTAS[nota][1]:
            for k in range(1, 11):
                nivel = np.maximum(nivel, k ** -.42 * np.exp(-paso * .2 * k ** .4) * np.exp(-(np.log2(eje / (hz * k)) / .05) ** 2))
        piso = .1 + .06 * np.sin(np.arange(cols) * .9 + q * 2 * np.pi / cuadros)
        altura = np.rint(np.maximum(nivel, piso) * filas).astype(int)
        for f in range(filas, 0, -1):
            out.append("".join(" " if h < f else "#" if h > f else "=" if h > 2 else "-" for h in altura))
    return out


def sonido(c, movil):
    w, cw, ch, filas = (420, 9, 14, 9) if movil else (920, 9, 15, 12)
    x = 20 if movil else 40
    cols, cuadros = (w - 2 * x) // cw, 16
    alto = filas * ch
    y = 84 if movil else 96
    texto = leopardo.renglones(espectro(cols, filas, cuadros), cw, ch, ch - 3)
    css = (f".pasa{{transform:translateY(-{alto * (cuadros - 4)}px);animation:pasa 3.2s steps({cuadros}) 10}}"
           f"@keyframes pasa{{from{{transform:none}}to{{transform:translateY(-{alto * cuadros}px)}}}}")
    size = 23 if movil else 34
    body = (words(x, 50 if movil else 64, c["sonido"], size, "b")
            + f'<svg x="{x}" y="{y}" width="{cols * cw}" height="{alto}"><g class="pasa a" font-size="15">{texto}</g></svg>'
            + words(x, y + alto + 38, c["abrir"], 20 if movil else 22, "a"))
    return hoja(w, y + alto + 62, body, f"{c['sonido']} {c['abrir']}", css)


def todas():
    out = {}
    for lang, c in COPY.items():
        for i in range(len(ANCHOS)):
            out[f"ojos-{lang}-{i}.svg"] = mirada(i, c)
        for m in (False, True):
            out[f"sonido-{lang}{'-mobile' if m else ''}.svg"] = sonido(c, m)
        for nombre, casos in CELDAS.items():
            for _, valor in casos:
                out[f"{nombre}-{lang}-{valor.lower()}.svg"] = celda(c["espejo"][nombre], c["valores"].get(valor, valor))
        out[f"nada-{lang}.svg"] = celda("???", c["nada"])  # solo sale como PNG
    for nombre, hz in NOTAS:
        out[f"tecla-{nombre.lower()}.svg"] = tecla(nombre, hz)
        out[f"onda-{nombre.lower()}.svg"] = onda(hz)
    return out


SITIO = {"en": "https://lanza17.github.io/Lanza17/en/vivo/", "es": "https://lanza17.github.io/Lanza17/vivo/"}
ALT = {
    "en": dict(ojos="Two leopard eyes in ASCII. They look toward the edge of your window as you resize it.",
               celdas="What your browser says about {}.", nota="Any page can know this. It needs no permission and no script.",
               tecla="Press to see the note {}.", onda="Waveform of {}, drawn in ASCII.", titulo="Click: it plays sound and follows your mouse"),
    "es": dict(ojos="Dos ojos de leopardo en ASCII. Miran hacia el borde de tu ventana cuando la cambi\xe1s de tama\xf1o.",
               celdas="Lo que tu navegador dice sobre: {}.", nota="Cualquier p\xe1gina puede saber esto. No necesita permiso ni scripts.",
               tecla="Toc\xe1 para ver la nota {}.", onda="Onda de {}, dibujada en ASCII.", titulo="Un clic: suena y sigue a tu mouse"),
}
IMG = ".github/assets/"


def foto(fuentes, respaldo, alt, ancho, extra=""):
    """<picture>: con scripts activados, SVG; si no, como en Tor mas seguro, el PNG."""
    s = "".join(f'<source media="{m}" srcset="{IMG}{f}">' for m, f in fuentes)
    return f'<picture>{s}<img src="{IMG}{respaldo}" width="{ancho}" alt="{html.escape(alt)}"{extra}></picture>'


def bloque(lang):
    """El HTML del README, para que las consultas y los dibujos salgan de la misma lista."""
    c, a, vivo = COPY[lang], ALT[lang], "(scripting: enabled)"
    ojos_ = [(f"(min-width: {n}px) and {vivo}", f"ojos-{lang}-{i}.svg") for i, n in reversed(list(enumerate(ANCHOS)))]
    ojos_.append(("(max-width: 600px)", f"ojos-{lang}-mobile.png"))
    celdas = "".join(foto([(f"{m} and {vivo}", f"{n}-{lang}-{v.lower()}.svg") for m, v in casos], f"nada-{lang}.png",
                          a["celdas"].format(c["espejo"][n].lower()), "33%") for n, casos in CELDAS.items())
    celu = "(max-width: 640px)"
    son = foto([(f"{celu} and {vivo}", f"sonido-{lang}-mobile.svg"), (celu, f"sonido-{lang}-mobile.png"), (vivo, f"sonido-{lang}.svg")],
               f"sonido-{lang}.png", f"{c['sonido']} {c['abrir']}", "920")
    notas = "\n".join(
        f'<details name="nota"><summary>{foto([(vivo, f"tecla-{n.lower()}.svg")], f"tecla-{n.lower()}.png", a["tecla"].format(n), "94%", ' align="middle"')}</summary>'
        f'{foto([(vivo, f"onda-{n.lower()}.svg")], f"onda-{n.lower()}.png", a["onda"].format(n), "920")}</details>' for n, _ in NOTAS)
    return (f'<div align="center">\n{foto(ojos_, f"ojos-{lang}.png", a["ojos"], "920")}\n<br>\n{celdas}\n<br>\n<sub>{a["nota"]}</sub>\n<br><br>\n'
            f'<a href="{SITIO[lang]}" title="{a["titulo"]}">{son}</a>\n</div>\n\n{notas}\n')


def fijas():
    """PNG de respaldo: nombre y SVG del que sale cada uno."""
    t = todas()
    out = {f"nada-{lang}.png": t[f"nada-{lang}.svg"] for lang in COPY}
    for lang in COPY:
        out |= {f"ojos-{lang}.png": t[f"ojos-{lang}-7.svg"], f"ojos-{lang}-mobile.png": t[f"ojos-{lang}-0.svg"],
                f"sonido-{lang}.png": t[f"sonido-{lang}.svg"], f"sonido-{lang}-mobile.png": t[f"sonido-{lang}-mobile.svg"]}
    for n, _ in NOTAS:
        out |= {f"{k}-{n.lower()}.png": t[f"{k}-{n.lower()}.svg"] for k in ("tecla", "onda")}
    return out
