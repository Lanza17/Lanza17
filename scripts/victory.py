"""Paneles del README de VIctory-GTX1060-ES: una parodia con dibujo y texto propios, en ingles y en primera persona.

Las imagenes viven aca porque aquel repositorio no admite archivos de imagen.
"""
from textwrap import wrap

import numpy as np

import leopardo
import sello
from lienzo import PALETTES, words
from secciones import BG, Panel

COLS, ROWS, CW, CH = 100, 40, 5, 7
FAN, ASPAS, CUADROS = (69, 20, 96), 7, 6  # centro en celdas y radio en pixeles; cuadros por aspa
YO = "agustin@lanza17:~$ "
EQUIPO = [("MY GPU", "GTX 1060 6 GB", "From 2016. Everyone called it dead. It didn't get the message"),
          ("MY CPU", "Core i5-8400", "Six cores. All of them working, none of them paying taxes"),
          ("MY CODE", "Rust", "It fights me before it compiles. It's usually right")]
BLANCOS = [("MEMORY", "6 GB goes fast. I throw out whatever the card can live without"),
           ("SIX CORES", "I split the work so decompression can't steal time from the frame"),
           ("LOADING", "I time the disk, I time the decompression, then I go after the slow one")]
LEGAL = ["I didn't start from zero. This is built on other people's work, VIctory and PascalVODKA among them. Several of those repos are offline after a Take-Two Interactive copyright claim.",
         "There are no game files in here. I'm not affiliated with Take-Two Interactive or Rockstar Games.",
         "No install steps and no support on this page. License: GPL-3.0. Third-party code belongs to its authors."]
TITULO = ["BRUTE", "FORCE"]
BAJADA = ["Running this on my 1060 is literally the definition of brute force",
          "Ten years old, 6 GB, zero mesh shaders, zero ray tracing, zero DLSS. Respect the old card"]
AVISO = "Unofficial parody. My GPU did not consent"
FIN = "Ok now serious"

# Letra propia de 5x7. Cada numero es un renglon; cada bit, un punto.
LETRAS = dict(B=(30, 17, 17, 30, 17, 17, 30), F=(31, 16, 16, 30, 16, 16, 16), K=(17, 18, 20, 24, 20, 18, 17), M=(17, 27, 21, 21, 17, 17, 17),
              N=(17, 25, 21, 19, 17, 17, 17), Q=(14, 17, 17, 17, 21, 18, 13), W=(17, 17, 17, 21, 21, 27, 17), Y=(17, 17, 10, 4, 4, 4, 4),
              Z=(31, 1, 2, 4, 8, 16, 31), A=(14, 17, 17, 31, 17, 17, 17), C=(15, 16, 16, 16, 16, 16, 15), E=(31, 16, 16, 30, 16, 16, 31), G=(15, 16, 16, 19, 17, 17, 15),
              H=(17, 17, 17, 31, 17, 17, 17), I=(31, 4, 4, 4, 4, 4, 31), L=(16, 16, 16, 16, 16, 16, 31), O=(14, 17, 17, 17, 17, 17, 14),
              P=(30, 17, 17, 30, 16, 16, 16), R=(30, 17, 17, 30, 20, 18, 17), S=(15, 16, 16, 14, 1, 1, 30), T=(31, 4, 4, 4, 4, 4, 4),
              U=(17, 17, 17, 17, 17, 17, 14), X=(17, 17, 10, 4, 10, 17, 17), **{" ": (0,) * 7, ".": (0, 0, 0, 0, 0, 24, 24)})


def cartel(texto, x, y, k, color, grosor=2):
    """Un titulo hecho de caracteres. Con grosor 2, cada punto son 2x2 letras y lleva sombra."""
    puntos = np.array([[b for c in texto for b in [LETRAS[c][f] >> (4 - i) & 1 for i in range(5)] + [0]] for f in range(7)], bool)
    m = puntos.repeat(grosor, 0).repeat(grosor, 1)
    m = np.pad(m, ((0, 1), (0, 2)))
    n = len(m)
    lleno = ["".join("@%#*"[min(3, f * 4 // n)] if v else " " for v in fila) for f, fila in enumerate(m)]
    capas = f'<g class="{color}">{leopardo.renglones(lleno, CW, CH)}</g>'
    if grosor == 2:
        s = np.roll(np.roll(m, 1, 0), 2, 1) & ~m
        capas = f'<g class="d">{leopardo.renglones(["".join(":" if v else " " for v in fila) for fila in s], CW, CH)}</g>' + capas
    return f'<g transform="translate({x} {y}) scale({k})" style="font:700 8px Consolas,\'DejaVu Sans Mono\',Menlo,\'Liberation Mono\',monospace">{capas}</g>'


def suave(d, ancho):
    return np.clip(.5 - d / ancho, 0, 1)


def placa():
    """La placa de video como relieve. Devuelve el cuerpo y los cuadros del ventilador."""
    x, y = np.meshgrid((np.arange(COLS) + .5) * CW, (np.arange(ROWS) + .5) * CH)
    caja = lambda x0, y0, x1, y1: np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1))  # noqa: E731
    carcasa = caja(34, 30, 486, 236)
    luz = np.clip(.62 - .42 * (y - 30) / 206 + .1 * np.sin((x + y) / 11), .1, 1)
    m = suave(carcasa, 5) * luz * .62
    m = np.maximum(m, suave(np.abs(carcasa + 5) - 2.5, 5) * .95)
    # Ranuras de aire, chapa de la salida de video y contactos dorados.
    for k in range(9):
        m = np.where(caja(62, 58 + k * 18, 214, 66 + k * 18) < 0, .06, m)
        m = np.where(np.abs(caja(62, 58 + k * 18, 214, 66 + k * 18)) < 3, .8, m)
    m = np.maximum(m, suave(caja(12, 14, 24, 262), 5) * .85)
    pines = suave(caja(120, 242, 330, 262), 4) * ((x // 10) % 2 == 0)
    cx, cy, r = FAN[0] * CW, FAN[1] * CH - 7, FAN[2]
    rr, th = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)
    zona = rr < r - 6
    aro = suave(np.abs(rr - r) - 3.5, 5)
    m = np.where(rr < r + 5, aro, m)
    cuadros = []
    for q in range(CUADROS):
        # Aspas anchas con el borde de ataque brillante y un hueco negro entre una y otra: asi el giro se nota.
        fase = (ASPAS * th / (2 * np.pi) - q / CUADROS + rr / 95) % 1
        aspa = np.where(fase < .66, .3 + .7 * (fase / .66) ** 1.6, 0)
        f = np.where(rr < 24, np.clip(1.05 - rr / 44, 0, 1), np.where(rr < 29, 0, aspa * (.7 + .3 * rr / r)))
        cuadros.append(np.where(zona, f, 0))
    return m, pines, cuadros


def glifo(m):
    azar = np.random.default_rng(1060).random(m.shape)
    return np.rint(np.clip(m + (azar - .5) * .08, 0, 1) * (len(leopardo.RAMP) - 1)).astype(int)


def dibujo(x, y, k):
    cuerpo, pines, cuadros = placa()
    x0, y0, w, h = (FAN[0] - 19) * CW, 1 * CH, 38 * CW, 36 * CH
    aspas = "".join(f'<g transform="translate(0 {q * h})">{leopardo.dibujar(glifo(f)[1:37, FAN[0] - 19:FAN[0] + 19], f[1:37, FAN[0] - 19:FAN[0] + 19] > .05)}</g>'
                    for q, f in enumerate(cuadros))
    return (f'<svg x="{x}" y="{y}" width="{COLS * CW * k:g}" height="{ROWS * CH * k:g}" viewBox="0 0 {COLS * CW} {ROWS * CH}"><defs>{leopardo.LUZ}</defs>'
            f'<g class="leo"><g filter="url(#z)">{leopardo.dibujar(glifo(cuerpo), cuerpo > .05)}</g>'
            f'<g class="a">{leopardo.dibujar(glifo(pines), pines > .3)}</g>'
            f'<svg x="{x0}" y="{y0}" width="{w}" height="{h}"><g class="aspas">{aspas}</g></svg></g></svg>')


# Gira siempre, a pedido: el README esta debajo de la lista de archivos y un giro corto termina antes de verse.
CSS = leopardo.LETRA + (f".leo{{fill:#b5a488}}.aspas{{fill:#efe6d6}}.aspas{{animation:gira .72s steps({CUADROS}) infinite}}"
                        f"@keyframes gira{{to{{transform:translateY(-{CUADROS * 36 * CH}px)}}}}"
                       # El chip ya se desvanecio a los 14 s: se saca del dibujo para no repintarlo con cada cuadro del ventilador.
                       "g[mask]{animation:fuera .1s 14s forwards}@keyframes fuera{to{visibility:hidden;display:none}}")


def titular(p, x, y, orden, texto, movil):
    """La orden de terminal y, debajo, el titulo en caracteres. En el celular entra partido."""
    p.texto(x, y + 6, YO + orden, 14, "m")
    y += 26
    for t in wrap(texto.upper(), 11 if movil else 30):
        p.sombras.append((x - 6, y - 6, len(t) * 34 + 12, 72))
        p.partes.append(cartel(t, x, y, 1.13, "b", 1))
        y += 70
    return y


def portada(movil):
    p = Panel(420 if movil else 920)
    x, y, k = (20, 56, 1.24) if movil else (40, 82, 1.4)
    p.texto(x, 34 if movil else 50, YO + "./victory-gtx1060", 15 if movil else 16, "a", True)
    for i, t in enumerate(TITULO):
        p.sombras.append((x - 8, y - 8, round(len(t) * 60 * k) + 16, round(98 * k) + 16))
        p.partes.append(cartel(t, x, y, k, "ba"[i]))
        y += round(112 * k)
    if movil:
        p.sombras.append((20, y, 380, 200))
        p.partes.append(dibujo(15, y, .78))
        y += 254
    else:
        p.sombras.append((470, 88, 430, 270))
        p.partes.append(dibujo(462, 92, .88))
        y += 40
    for i, t in enumerate(BAJADA):
        y = p.parrafo(x, y, t, 37 if movil else 90, 17 if movil else 16, "bt"[i], 26) + 6
    y += 10
    p.texto(x, y, AVISO, 13 if movil else 14, "m")
    return p.svg(y + 28, (390, 400, 130) if movil else (300, 470, 160), " ".join(TITULO), CSS)


def fichas(orden, titulo, filas, movil):
    """Tres columnas en compu y una lista en el celular."""
    p = Panel(420 if movil else 920)
    x = 20 if movil else 40
    y = titular(p, x, 30 if movil else 40, orden, titulo, movil) + 14
    fin = y
    for i, (nombre, *resto) in enumerate(filas):
        cx, cy = (x, y) if movil else (40 + i * 290, y)
        n = 42 if movil else 28
        p.partes.append(words(cx, cy, "=" * n, 15, "d", False))
        p.texto(cx, cy + 32, nombre, 22, "a", True)
        cy += 62
        if len(resto) == 2:
            p.texto(cx, cy, resto[0], 17, "b", True)
            cy += 28
        cy = p.parrafo(cx, cy, resto[-1], 37 if movil else 25, 17 if movil else 16, "t", 25)
        if movil:
            y = cy + 14
        fin = max(fin, cy)
    return p.svg(fin + 14, (390, 40, 130) if movil else (860, 60, 160), titulo)


def legal(movil):
    p = Panel(420 if movil else 920)
    x = 20 if movil else 40
    y = titular(p, x, 30 if movil else 40, "cat legal.txt", FIN, movil) + 18
    for t in LEGAL:
        y = p.parrafo(x, y, t, 41 if movil else 50, 15 if movil else 16, "t", 23) + 13
    lado, sx, sy = (300, 60, y) if movil else (310, 570, 112)
    p.partes.append(f'<svg x="{sx}" y="{sy}" width="{lado}" height="{lado}" viewBox="0 0 {sello.SIZE} {sello.SIZE}">{sello.body(BG)}</svg>')
    p.sombras.append((sx + 10, sy + 10, lado - 20, lado - 20))
    lema = "azoth \xb7 gemini \xb7 orpimentum \xb7 rubedo \xb7 antimonium"
    fin = max(y, sy + lado) + 26
    p.texto(round((p.w - len(lema) * 7.5) / 2), fin, lema, 12.5, "m")
    return p.svg(fin + 20, (390, 60, 120) if movil else (60, 440, 140), FIN, sello.css(PALETTES["dark"]["b"], PALETTES["dark"]["a"]))


def todas():
    hechas = dict(cover=portada, rig=lambda m: fichas("cat rig.txt", "My rig", EQUIPO, m),
                  targets=lambda m: fichas("cat targets.txt", "What I squeeze", BLANCOS, m), legal=legal)
    return {f"victory-en-{n}{'-mobile' if m else ''}.svg": f(m) for n, f in hechas.items() for m in (False, True)}


def readme():
    """El README completo de aquel repositorio. Todo el texto de los paneles va tambien en el alt."""
    base = "https://raw.githubusercontent.com/Lanza17/Lanza17/main/.github/assets/victory-en-"
    alt = dict(cover=" ".join(TITULO) + ". " + ". ".join(BAJADA + [AVISO]) + ". Drawing: a graphics card in ASCII with its fan spinning.",
               rig="My rig. " + " ".join(f"{a}, {b}: {c}." for a, b, c in EQUIPO),
               targets="What I squeeze. " + " ".join(f"{a}: {b}." for a, b in BLANCOS),
               legal=FIN + ". " + " ".join(LEGAL))
    fotos = "\n".join(
        f'<picture>\n  <source media="(max-width: 640px) and (scripting: enabled)" srcset="{base}{n}-mobile.svg">\n'
        f'  <source media="(max-width: 640px)" srcset="{base}{n}-mobile.png">\n  <source media="(scripting: enabled)" srcset="{base}{n}.svg">\n'
        f'  <img src="{base}{n}.png" width="920" alt="{t}">\n</picture>' for n, t in alt.items())
    return (f'<div align="center">\n\n{fotos}\n\n<br>\nUnofficial parody. Not affiliated with Take-Two Interactive or Rockstar Games.<br>\n<a href="LICENSE">License</a> &nbsp;\xb7&nbsp; <a href="docs/asset-policy.md">What never goes in this repo</a>'
            f' &nbsp;\xb7&nbsp; <a href="https://github.com/Lanza17">Lanza17</a>\n\n</div>\n')


if __name__ == "__main__":
    print(readme().encode("ascii", "xmlcharrefreplace").decode(), end="")
