"""El circuito que vive abajo del pelaje, en ASCII. Tambien es un mosaico sin costuras.

Se parte el plano en bloques, como en un chip real: entre bloque y bloque quedan
canales con pistas, y cada bloque se llena con un tipo de celda.
"""
import re

import numpy as np

import pelaje

COLUMNAS, FILAS = pelaje.COLUMNAS, pelaje.FILAS
CELDAS = ["[]", "::", "|:", "=-", "##", "||", "+-", "01", ".:"]


def partir(rng, x, y, w, h):
    """Divide un rectangulo dejando un canal de pistas entre las partes."""
    if w > 26 or (w > 14 and w > 2.6 * h):
        c = int(rng.integers(w // 3, 2 * w // 3))
        return partir(rng, x, y, c - 1, h) + partir(rng, x + c + 2, y, w - c - 2, h)
    if h > 11:
        c = int(rng.integers(h // 3, 2 * h // 3))
        return partir(rng, x, y, w, c) + partir(rng, x, y + c + 1, w, h - c - 1)
    return [(x, y, w, h)]


def mosaico(oculto=""):
    rng = np.random.default_rng(1060)
    plano = np.full((FILAS, COLUMNAS), " ")
    bloques = partir(rng, 0, 0, COLUMNAS - 3, FILAS - 1)
    libre = np.ones_like(plano, bool)
    for x, y, w, h in bloques:
        libre[y:y + h, x:x + w] = False
    # Un canal libre lleva una pista: vertical, horizontal o un cruce.
    for y, x in np.argwhere(libre):
        lados = libre[y, x - 1] and libre[y, (x + 1) % COLUMNAS]
        alturas = libre[y - 1, x] and libre[(y + 1) % FILAS, x]
        plano[y, x] = "+" if lados and alturas else "-" if lados else "|" if alturas and x % 3 else ":"
    for x, y, w, h in bloques:
        if w < 5 or h < 3:
            continue
        plano[y, x:x + w] = plano[y + h - 1, x:x + w] = "-"
        plano[y:y + h, x] = plano[y:y + h, x + w - 1] = "|"
        plano[[y, y, y + h - 1, y + h - 1], [x, x + w - 1, x, x + w - 1]] = "+"
        celda = CELDAS[rng.integers(len(CELDAS))]
        for j in range(y + 1, y + h - 1):
            for i in range(x + 2, x + w - 2):
                plano[j, i] = str(rng.integers(2)) if celda == "01" else celda[(i - x) % 2]
        if h > 6:  # decodificador: parte en dos la memoria
            plano[y + h // 2, x + 1:x + w - 1] = "="
    if oculto:
        if not re.fullmatch(r"[a-z ]{1,16}", oculto):
            raise ValueError("La palabra oculta lleva hasta 16 letras minusculas sin acento.")
        x, y, w, h = max((b for b in bloques if b[2] > len(oculto) + 6), key=lambda b: (b[3], b[2]))
        c = x + (w - len(oculto) - 2) // 2
        plano[y + h // 2, c:c + len(oculto) + 2] = list(f" {oculto} ")
    return ["".join(f) for f in plano]


def css(oculto):
    return '"' + "\\A ".join(mosaico(oculto)) + '"'


if __name__ == "__main__":
    print("\n".join(mosaico("medilo")))
