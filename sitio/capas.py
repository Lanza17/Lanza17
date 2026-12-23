"""Convierte un retrato en HTML: capas de texto superpuestas, una por nivel de brillo.

El SVG guarda la posición de cada carácter. Acá la posición la dan los espacios
de una tipografía monoespaciada, que casi no pesan una vez comprimidos. El
retrato no necesita SVG, imágenes ni JavaScript para verse y moverse.
"""
import html
from collections import defaultdict

import numpy as np

import leopardo
import sello

RAMP = leopardo.RAMP
BANDA = 6  # filas que respiran juntas: menos bandas, menos capas para la placa de video


# El retrato del leopardo tiene columnas vacías a los costados: se recortan.
_usadas = np.flatnonzero(leopardo.FG.any(axis=0))
IZQUIERDA, COLUMNAS = int(_usadas[0]), int(_usadas[-1] - _usadas[0] + 1)


def bloque(celdas):
    """Una capa por nivel. Devuelve la primera fila y el HTML."""
    y0 = min(c[0] for c in celdas)
    niveles = defaultdict(lambda: defaultdict(dict))
    for y, x, g, nivel in celdas:
        if g:
            niveles[nivel][y - y0][x] = RAMP[g]
    out = []
    for nivel, filas in sorted(niveles.items(), key=lambda n: str(n[0])):
        lineas = ["".join(filas[y].get(x, " ") for x in range(max(filas[y]) + 1)) if y in filas else ""
                  for y in range(max(filas) + 1)]
        out.append(f'<i class="l{nivel}">{html.escape(chr(10).join(lineas), quote=False)}</i>')
    return y0, "".join(out)


def grupo(clase, celdas, retraso=None):
    y0, capas = bloque(celdas)
    demora = f";animation-delay:{retraso:.2f}s" if retraso is not None else ""
    return f'<b class="{clase}" style="--y:{y0}{demora}">{capas}</b>'


def fundido(base, estados, zonas, demora, clases):
    """Separa lo que no cambia de lo que respira, y agrupa lo que respira por zona."""
    (g0, l0), (g1, l1) = estados
    quieto, bajo, alto = [], defaultdict(list), defaultdict(list)
    for y, x in np.argwhere(base):
        tenue, brillo = (y, x, g0[y, x], l0[y, x]), (y, x, g1[y, x], l1[y, x])
        if tenue == brillo:
            quieto.append(tenue)
        else:
            bajo[zonas[y, x]].append(tenue)
            alto[zonas[y, x]].append(brillo)
    out = [grupo("q", quieto)]
    for z in sorted(bajo):
        out += [grupo(clases[0], bajo[z], demora(z)), grupo(clases[1], alto[z], demora(z))]
    return out


def leopardo_html():
    corte = np.s_[:, IZQUIERDA:IZQUIERDA + COLUMNAS]
    a, b = ([m[corte] for m in leopardo.state(g)] for g in (0.88, 1.10))
    fondo, zona_ojos, iris = (m[corte] for m in (leopardo.FG, leopardo.EYES, leopardo.IRIS))
    filas = np.mgrid[0:leopardo.ROWS, 0:COLUMNAS][0] // BANDA
    out = fundido(fondo & ~zona_ojos, (a, b), filas,
                  lambda z: z * 0.26, ("lo", "hi"))
    ojos = [(y, x, b[0][y, x], "e" if iris[y, x] else b[1][y, x])
            for y, x in np.argwhere(fondo & zona_ojos)]
    out.append(grupo("ojos", ojos))
    visibles = int((b[0] > 0).sum())
    return "".join(out), visibles


def sello_html():
    a, b = sello.state(sello.BASE, 0.74), sello.state(sello.BASE, 1.12)
    fondo = sello.BASE > 0.045
    out = fundido(fondo & ~sello.GOLD, (a, b), sello.SECTOR,
                  lambda z: z * 2 * sello.TURN / sello.SECTORS, ("slo", "shi"))
    out.append(grupo("sol", [(y, x, b[0][y, x], "g") for y, x in np.argwhere(fondo & sello.GOLD)]))
    g, _ = sello.state(sello.HIDDEN, 1)
    out.append(grupo("velo", [(y, x, g[y, x], "g") for y, x in np.argwhere(sello.HIDDEN > 0.12)]))
    return "".join(out)
