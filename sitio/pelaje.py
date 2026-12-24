"""Pelaje de leopardo de las nieves en ASCII, para el fondo de la pagina.

Es un mosaico: los bordes coinciden, asi se repite sin costuras. Usa la misma
rampa de caracteres que el retrato. Las rosetas son anillos rotos e irregulares
y entre ellas hay pelo corto y manchas chicas.
"""
import numpy as np

import leopardo

COLUMNAS, FILAS = 96, 48
CW, CH = 5, 8.6  # proporcion de cada caracter en la pagina
ANCHO, ALTO = COLUMNAS * CW, FILAS * CH


def ruido(rng, x, y, ondas, escala):
    """Suma de ondas que calzan en el mosaico."""
    total = np.zeros_like(x)
    for _ in range(ondas):
        a, b = rng.integers(-escala, escala + 1, 2)
        total += np.sin(2 * np.pi * (a * x / ANCHO + b * y / ALTO) + rng.uniform(0, 2 * np.pi))
    return total / np.sqrt(ondas)


def centros(rng, cantidad):
    """Puntos separados entre si, tambien a traves de los bordes."""
    puntos = []
    for _ in range(cantidad):
        mejores = rng.uniform((0, 0), (ANCHO, ALTO), (60, 2))
        if puntos:
            d = np.abs(mejores[:, None] - np.array(puntos)[None])
            d = np.minimum(d, np.array((ANCHO, ALTO)) - d)
            mejores = mejores[np.hypot(d[..., 0], d[..., 1]).min(axis=1).argmax()][None]
        puntos.append(mejores[0])
    return puntos


def mosaico():
    rng = np.random.default_rng(17)
    x, y = np.meshgrid((np.arange(COLUMNAS) + .5) * CW, (np.arange(FILAS) + .5) * CH)
    dx, dy = 5 * ruido(rng, x, y, 9, 7), 5 * ruido(rng, x, y, 9, 7)
    lum = np.zeros_like(x)
    for px, py in centros(rng, 32):
        u = (x + dx - px + ANCHO / 2) % ANCHO - ANCHO / 2
        v = (y + dy - py + ALTO / 2) % ALTO - ALTO / 2
        giro, radio, aplasta = rng.uniform(0, np.pi), rng.uniform(19, 28), rng.uniform(.72, .95)
        a, b = u * np.cos(giro) + v * np.sin(giro), (v * np.cos(giro) - u * np.sin(giro)) / aplasta
        r, angulo = np.hypot(a, b), np.arctan2(b, a)
        # Tres o cuatro cortes convierten el anillo en una roseta.
        n, fase = rng.integers(3, 5), rng.uniform(0, 2 * np.pi)
        corte = np.clip(1.5 * np.abs(np.cos((n * angulo + fase) / 2)) - .12, 0, 1)
        anillo = np.exp(-((r - radio) / 6.6) ** 2) * corte
        lum = np.maximum.reduce([lum, anillo, .22 * (r < radio - 4)])
    pelo = .13 + .07 * ruido(rng, x, y, 12, 22)
    lum = np.maximum(lum, pelo) + rng.uniform(-.06, .06, x.shape)
    glifo = np.rint(np.clip(lum, 0, .96) * (len(leopardo.RAMP) - 1)).astype(int)
    return ["".join(leopardo.RAMP[g] for g in fila) for fila in glifo]


def css():
    """El mosaico como texto de CSS: se escribe una vez y se repite sin copiarlo."""
    return '"' + "\\A ".join(mosaico()) + '"'


if __name__ == "__main__":
    print("\n".join(mosaico()))
