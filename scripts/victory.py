"""Paneles del README de VIctory-GTX1060-ES: una parodia con dibujo y texto propios.

Las imágenes viven acá porque aquel repositorio no admite archivos de imagen.
"""
from textwrap import wrap

import numpy as np

import leopardo
import sello
from lienzo import PALETTES, words
from secciones import BG, Panel

COLS, ROWS, CW, CH = 100, 40, 5, 7
FAN, CUADROS = (69, 20, 88), 4  # centro del ventilador en celdas y radio en píxeles
REPARTO = [("LA PLACA", "GTX 1060 6 GB", "Es de 2016. Nadie le avisó que se podía jubilar."),
           ("EL PROCESADOR", "Core i5-8400", "Seis núcleos. Los seis dicen que fue otro."),
           ("EL CÓDIGO", "Rust", "Se queja antes de empezar. Suele tener razón.")]
GOLPES = [("LA MEMORIA", "Qué se puede tirar por la ventana antes de quedarse sin lugar."),
          ("LOS NÚCLEOS", "Cómo repartir el trabajo entre seis sin que ninguno frene al resto."),
          ("LA CARGA", "Cuánta culpa tiene el disco y cuánta la descompresión.")]
LEGAL = ["Deriva de proyectos de terceros, entre ellos VIctory y PascalVODKA. Varios ya no están disponibles por un reclamo de derechos de autor de Take-Two Interactive.",
         "No incluye archivos del juego. No está afiliado a Take-Two Interactive ni a Rockstar Games.",
         "Esta página no ofrece instalación ni soporte. Licencia GPL-3.0; el código de terceros es de sus autores."]
TITULO, BAJADA = ["SEIS GIGAS.", "CERO EXCUSAS."], ["Una placa de 2016 se mete con un", "renderizador que le queda grande."]
AVISO = "Parodia no oficial. Ninguna placa fue lastimada."


# Letra propia de 5x7. Cada número es un renglón; cada bit, un punto.
LETRAS = dict(A=(14, 17, 17, 31, 17, 17, 17), C=(15, 16, 16, 16, 16, 16, 15), E=(31, 16, 16, 30, 16, 16, 31), G=(15, 16, 16, 19, 17, 17, 15),
              H=(17, 17, 17, 31, 17, 17, 17), I=(31, 4, 4, 4, 4, 4, 31), L=(16, 16, 16, 16, 16, 16, 31), O=(14, 17, 17, 17, 17, 17, 14),
              P=(30, 17, 17, 30, 16, 16, 16), R=(30, 17, 17, 30, 20, 18, 17), S=(15, 16, 16, 14, 1, 1, 30), T=(31, 4, 4, 4, 4, 4, 4),
              U=(17, 17, 17, 17, 17, 17, 14), X=(17, 17, 10, 4, 10, 17, 17), **{" ": (0,) * 7, ".": (0, 0, 0, 0, 0, 24, 24)})
LETRAS["\u00c1"] = LETRAS["A"]


def cartel(texto, x, y, k, color, grosor=2):
    """Un título hecho de caracteres. Con grosor 2, cada punto son 2x2 letras y lleva sombra."""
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
        aspa = np.cos(9 * (th - q * 2 * np.pi / 9 / CUADROS) + rr / 13)
        f = np.where(rr < 22, np.clip(1.05 - rr / 40, 0, 1), np.clip(.5 + .62 * aspa, 0, 1) * (.55 + .4 * rr / r))
        cuadros.append(np.where(zona, f, 0))
    return m, pines, cuadros


def glifo(m):
    azar = np.random.default_rng(1060).random(m.shape)
    return np.rint(np.clip(m + (azar - .5) * .08, 0, 1) * (len(leopardo.RAMP) - 1)).astype(int)


def dibujo(x, y, k):
    cuerpo, pines, cuadros = placa()
    x0, y0, w, h = (FAN[0] - 18) * CW, 1 * CH, 36 * CW, 36 * CH
    aspas = "".join(f'<g transform="translate(0 {q * h})">{leopardo.dibujar(glifo(f)[1:37, FAN[0] - 18:FAN[0] + 18], f[1:37, FAN[0] - 18:FAN[0] + 18] > .05)}</g>'
                    for q, f in enumerate(cuadros))
    return (f'<svg x="{x}" y="{y}" width="{COLS * CW * k:g}" height="{ROWS * CH * k:g}" viewBox="0 0 {COLS * CW} {ROWS * CH}"><defs>{leopardo.LUZ}</defs>'
            f'<g class="leo"><g filter="url(#z)">{leopardo.dibujar(glifo(cuerpo), cuerpo > .05)}</g>'
            f'<g class="a">{leopardo.dibujar(glifo(pines), pines > .3)}</g>'
            f'<svg x="{x0}" y="{y0}" width="{w}" height="{h}"><g class="aspas">{aspas}</g></svg></g></svg>')


# El ventilador gira doce segundos y se detiene, como el resto de las animaciones del perfil.
CSS = leopardo.LETRA + (f".leo{{fill:#b5a488}}.aspas{{animation:gira .4s steps({CUADROS}) 30}}"
                        f"@keyframes gira{{to{{transform:translateY(-{CUADROS * 36 * CH}px)}}}}")


def titular(p, x, y, texto, movil):
    """Título de sección en caracteres; en el celular, una línea por cada tramo que entra."""
    for t in wrap(texto.upper(), 11 if movil else 30):
        p.sombras.append((x - 6, y - 6, len(t) * 34 + 12, 72))
        p.partes.append(cartel(t, x, y, 1.13, "b", 1))
        y += 70
    return y


def portada(movil):
    p = Panel(420 if movil else 920)
    if movil:
        x, y, k, lineas = 20, 58, .78, [(w, "ab"[i == 0]) for i, t in enumerate(TITULO) for w in t.split()]
    else:
        x, y, k, lineas = 40, 72, 1.07, [(t, "ab"[i == 0]) for i, t in enumerate(TITULO)]
    p.texto(x, 36 if movil else 48, "VICTORY-GTX1060-ES", 16, "a", True)
    for t, color in lineas:
        p.sombras.append((x - 8, y - 8, round(len(t) * 60 * k) + 16, round(98 * k) + 16))
        p.partes.append(cartel(t, x, y, k, color))
        y += round(112 * k)
    if movil:
        p.sombras.append((20, y, 380, 200))
        p.partes.append(dibujo(15, y, .78))
        y += 262
    else:
        p.sombras.append((440, y, 440, 260))
        p.partes.append(dibujo(446, y + 2, .9))
        y += 76
    for t in BAJADA:
        p.texto(x, y, t, 17)
        y += 26
    y = y + 18 if movil else 556
    p.texto(x, y, AVISO, 12.5 if movil else 14, "m")
    return p.svg(y + 28, (390, 400, 130) if movil else (300, 470, 160), " ".join(TITULO), CSS)


def fichas(titulo, filas, movil):
    """Tres columnas en compu y una lista en el celular."""
    p = Panel(420 if movil else 920)
    x = 20 if movil else 40
    y = titular(p, x, 30 if movil else 40, titulo, movil) + 14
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
    y = titular(p, x, 30 if movil else 40, "Hasta acá los chistes", movil) + 18
    for t in LEGAL:
        y = p.parrafo(x, y, t, 41 if movil else 50, 15 if movil else 16, "t", 23) + 13
    lado, sx, sy = (300, 60, y) if movil else (310, 570, 112)
    p.partes.append(f'<svg x="{sx}" y="{sy}" width="{lado}" height="{lado}" viewBox="0 0 {sello.SIZE} {sello.SIZE}">{sello.body(BG)}</svg>')
    p.sombras.append((sx + 10, sy + 10, lado - 20, lado - 20))
    lema = "azoth · gemini · orpimentum · rubedo · antimonium"
    fin = max(y, sy + lado) + 26
    p.texto(round((p.w - len(lema) * 7.5) / 2), fin, lema, 12.5, "m")
    return p.svg(fin + 20, (390, 60, 120) if movil else (60, 440, 140), "Hasta acá los chistes.", sello.css(PALETTES["dark"]["b"], PALETTES["dark"]["a"]))


def todas():
    hechas = dict(portada=portada, reparto=lambda m: fichas("Reparto", REPARTO, m), golpes=lambda m: fichas("Los tres golpes", GOLPES, m), legal=legal)
    return {f"victory-{n}{'-mobile' if m else ''}.svg": f(m) for n, f in hechas.items() for m in (False, True)}


def readme():
    """El README completo de aquel repositorio. Todo el texto de los paneles va también en el alt."""
    base = "https://raw.githubusercontent.com/Lanza17/Lanza17/main/.github/assets/victory-"
    alt = dict(portada=" ".join(TITULO + BAJADA) + " " + AVISO + " Dibujo: una placa de video en ASCII.",
               reparto="Reparto. " + " ".join(f"{a}, {b}: {c}" for a, b, c in REPARTO),
               golpes="Los tres golpes. " + " ".join(f"{a}: {b}" for a, b in GOLPES),
               legal="Hasta acá los chistes. " + " ".join(LEGAL))
    fotos = "\n".join(
        f'<picture>\n  <source media="(max-width: 640px) and (scripting: enabled)" srcset="{base}{n}-mobile.svg">\n'
        f'  <source media="(max-width: 640px)" srcset="{base}{n}-mobile.png">\n  <source media="(scripting: enabled)" srcset="{base}{n}.svg">\n'
        f'  <img src="{base}{n}.png" width="920" alt="{t}">\n</picture>' for n, t in alt.items())
    return (f'<div align="center">\n\n{fotos}\n\n<br>\nParodia no oficial, sin relación con Take-Two Interactive ni con Rockstar Games.<br>\n<a href="LICENSE">Licencia</a> &nbsp;·&nbsp; <a href="docs/asset-policy.md">Qué no entra en este repo</a>'
            f' &nbsp;·&nbsp; <a href="https://github.com/Lanza17">Lanza17</a>\n\n</div>\n')


if __name__ == "__main__":
    print(readme(), end="")
