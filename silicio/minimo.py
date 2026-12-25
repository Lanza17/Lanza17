"""Convierte "existe un circuito de r piezas que hace esto" en una lista de clausulas.

Si las clausulas no se pueden cumplir, ese circuito no existe. No usa nada fuera de Python.

Alcanza con mirar piezas que dan 0 cuando reciben (0, 0): si todas las salidas valen 0 en
el caso cero, negar las piezas que ahi valen 1 deja un circuito del mismo tamano que hace lo mismo.

Un circuito con la menor cantidad de piezas cumple ademas dos cosas, y por eso se piden:
  - toda pieza depende de sus dos cables (si no, se podria sacar);
  - toda pieza se usa (idem).
Entre los que tienen esa cantidad se mira uno solo: el primero al ordenarlos por la lista de sus pares
de cables, donde (j, k) va antes que (b, a) si k < a, o si k = a y j < b. En ese circuito:
  - si una pieza no usa a la anterior, su par no es menor (si no, se intercambian y queda antes);
  - si una pieza mira j y k, ninguna otra mira a esa pieza junto con j o con k (si no, podria
    mirar j y k directamente, que es un par menor);
  - si dos entradas vecinas se pueden cambiar entre si sin que cambien las salidas, la primera
    pieza que usa una sola de las dos usa la menor (si no, se cambian y queda antes).
Las tres salen del mismo "primero", asi que valen juntas. Como eso vale para el minimo, hay que descartar 1, 2, ... r piezas, una cantidad por vez.
"""
from itertools import count


def pares(i):
    return [(j, k) for k in range(i) for j in range(k)]


def iguales(n, salidas, p):
    """Cambiar la entrada p por la p + 1 deja todas las salidas como estaban."""
    def cambiar(t):
        return t ^ (3 << p) if (t >> p ^ t >> p + 1) & 1 else t
    return all((tabla >> t ^ tabla >> cambiar(t)) & 1 == 0 for tabla in salidas for t in range(1 << n))


def clausulas(n, salidas, r):
    """salidas: tablas de verdad como enteros. Devuelve (clausulas, variables)."""
    entradas = [sum(1 << t for t in range(1 << n) if t >> i & 1) for i in range(n)]
    if any(s & 1 for s in salidas):
        raise ValueError("alguna salida vale 1 en el caso cero")
    if 0 in salidas or set(entradas) & set(salidas) or len(set(salidas)) < len(salidas):
        raise ValueError("alguna salida es constante, repetida o igual a una entrada")
    nueva, casos, piezas = count(1), range(1, 1 << n), range(n, n + r)
    x = {(i, t): next(nueva) for i in piezas for t in casos}                 # valor de la pieza i en el caso t
    s = {(i, *p): next(nueva) for i in piezas for p in pares(i)}             # la pieza i mira los cables p
    f = {(i, v): next(nueva) for i in piezas for v in (1, 2, 3)}             # que da la pieza i con (1,0) (0,1) (1,1)
    g = {(h, i): next(nueva) for h in range(len(salidas)) for i in piezas}   # la salida h es la pieza i
    out = []
    for i in piezas:
        out.append([s[i, j, k] for j, k in pares(i)])
        for j, k in pares(i):
            for t in casos:
                for v in range(4):
                    si = [-s[i, j, k]]
                    for cable, bit in ((j, v & 1), (k, v >> 1)):
                        if cable >= n:
                            si.append(-x[cable, t] if bit else x[cable, t])
                        elif (t >> cable & 1) != bit:
                            break
                    else:
                        if v:
                            out += [si + [-f[i, v], x[i, t]], si + [f[i, v], -x[i, t]]]
                        else:
                            out.append(si + [-x[i, t]])
        # Ni constante, ni copia de un cable, ni copia del otro.
        out += [[f[i, 1], f[i, 2], f[i, 3]], [f[i, 1], -f[i, 2], -f[i, 3]], [-f[i, 1], f[i, 2], -f[i, 3]]]
        out.append([g[h, i] for h in range(len(salidas))] + [v for (_, *p), v in s.items() if i in p])
        if i + 1 in piezas:
            out += [[-s[i, j, k], -s[i + 1, a, b]] for j, k in pares(i) for a, b in pares(i) if (b, a) < (k, j)]
        for j, k in pares(i):
            out += [[-s[i, j, k], -s[m, w, i]] for m in range(i + 1, n + r) for w in (j, k)]
    for p in range(n - 1):
        if iguales(n, salidas, p):
            for (i, *par), v in s.items():
                if p + 1 in par and p not in par:
                    out.append([-v] + [s[m, *q] for m in range(n, i) for q in pares(m) if p in q and p + 1 not in q])
    for h, tabla in enumerate(salidas):
        out.append([g[h, i] for i in piezas])
        out += [[-g[h, i], x[i, t] if tabla >> t & 1 else -x[i, t]] for i in piezas for t in casos]
    return out, (s, f, g)
