"""Dos redes de 25 nodos. En una todo pasa por el centro; en la otra, cada nodo habla con sus vecinos.

Se saca el nodo con mas conexiones y se cuentan los pares que todavia pueden comunicarse.

  python red.py
"""
from itertools import combinations

LADO = 5
NODOS = [(x, y) for y in range(LADO) for x in range(LADO)]
CENTRO = (LADO // 2, LADO // 2)
CON_CENTRO = {(CENTRO, n) for n in NODOS if n != CENTRO}
SIN_CENTRO = {(a, b) for a, b in combinations(NODOS, 2) if abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1}


def pares(red, caido):
    """Pares de nodos que siguen comunicados, directa o indirectamente, sin el nodo caido."""
    faltan, total = {n for n in NODOS if n != caido}, 0
    while faltan:
        grupo, borde = set(), {next(iter(faltan))}
        while borde:
            n = borde.pop()
            grupo.add(n)
            borde |= {b if a == n else a for a, b in red if n in (a, b)} & faltan - grupo
        total += len(grupo) * (len(grupo) - 1) // 2
        faltan -= grupo
    return total


POSIBLES = (len(NODOS) - 1) * (len(NODOS) - 2) // 2
CON = pares(CON_CENTRO, CENTRO)
# En la red sin centro no importa cual caiga: se prueban todos y se informa el peor caso.
SIN = min(pares(SIN_CENTRO, n) for n in NODOS)

if __name__ == "__main__":
    print(f"Con centro: {CON} de {POSIBLES} pares comunicados")
    print(f"Sin centro: {SIN} de {POSIBLES} pares comunicados, caiga el nodo que caiga")
