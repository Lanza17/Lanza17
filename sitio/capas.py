"""Convierte un retrato en texto corrido: un carácter, un byte, una sola vez.

El brillo no se guarda. Lo calcula el navegador: multiplica el texto por una copia borrosa de sí
mismo, así donde hay muchos caracteres densos queda claro y donde hay pocos queda oscuro.
La posición la da la tipografía monoespaciada. No necesita SVG, imágenes ni JavaScript.
"""
import html

import numpy as np

import leopardo
import sello

RAMP = leopardo.RAMP
# El retrato del leopardo tiene columnas vacías a los costados: se recortan.
_usadas = np.flatnonzero(leopardo.FG.any(axis=0))
IZQUIERDA, COLUMNAS = int(_usadas[0]), int(_usadas[-1] - _usadas[0] + 1)


def texto(glifos, donde):
    return ["".join(RAMP[g] if d else " " for g, d in zip(*f)).rstrip() for f in zip(glifos, donde)]


def tinta(filas):
    """El texto como valor de CSS: se escribe una vez y se usa dos, nítido y borroso."""
    return '"' + "\\A ".join(filas) + '"'


def detalle(clase, glifos, donde):
    """Pocos caracteres de otro color, desde la primera fila donde aparecen."""
    y, x = (int(np.flatnonzero(donde.any(axis=e))[0]) for e in (1, 0))
    filas = texto(glifos[y:, x:], donde[y:, x:])
    while not filas[-1]:
        filas.pop()
    return f'<b class="{clase}" style="--y:{y};--x:{x}">{html.escape(chr(10).join(filas), quote=False)}</b>'


def leopardo_partes():
    """Devuelve (texto del cuerpo, HTML de los ojos, cantidad de caracteres)."""
    corte = np.s_[:, IZQUIERDA:IZQUIERDA + COLUMNAS]
    g = leopardo.state(1.10)[0][corte]
    iris = leopardo.IRIS[corte] & leopardo.FG[corte]
    return tinta(texto(g, ~iris)), detalle("ojos", g, iris), int((g > 0).sum())


def sello_partes():
    g = sello.state(sello.BASE, 1.12)[0]
    fondo = sello.BASE > 0.045
    v = sello.state(sello.HIDDEN, 1)[0]
    return (tinta(texto(g, fondo & ~sello.GOLD)),
            detalle("sol", g, fondo & sello.GOLD) + detalle("velo", v, sello.HIDDEN > 0.12))
