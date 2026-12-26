"""Propone circuitos chicos y demostraciones. Nadie tiene que creerle: verificar.py revisa todo.

  python -m pip install python-sat
  python buscar.py sumador      uno solo; el contador puede tardar varios minutos
"""
import lzma
import sys
from collections import defaultdict
from pathlib import Path

from pysat.solvers import Solver

import circuito
import minimo

SIGNO = {(1, 1, 0): ("^", 0), (0, 0, 1): ("&", 0), (1, 1, 1): ("|", 0), (1, 0, 0): (">", 0), (0, 1, 0): (">", 1)}


def proponer(entradas, salidas, r):
    """Un circuito de r piezas, o None si el buscador no encuentra."""
    salidas = dict(sorted(salidas.items()))
    cl, (s, f, g) = minimo.clausulas(len(entradas), list(salidas.values()), r)
    with Solver("cadical195", bootstrap_with=cl) as b:
        if not b.solve():
            return None
        si = {v for v in b.get_model() if v > 0}
    piezas = []
    for i in range(len(entradas), len(entradas) + r):
        a, b = next((j, k) for (p, j, k), v in s.items() if p == i and v in si)
        signo, vuelta = SIGNO[tuple(int(f[i, v] in si) for v in (1, 2, 3))]
        piezas.append((signo, b, a) if vuelta else (signo, a, b))
    donde = [next(i for (p, i), v in g.items() if p == h and v in si) for h in range(len(salidas))]
    return circuito.Circuito(tuple(entradas), tuple(piezas), tuple(zip(salidas, donde)))


def demostrar(cl):
    """Demostracion de que cl no se puede cumplir, con los pasos justificados (formato LRAT)."""
    with Solver("cadical195", bootstrap_with=cl, with_proof=True) as b:
        if b.solve():
            raise ValueError("se puede cumplir")
        pasos = b.get_proof()
    base, mira, id_de, unidades = {}, defaultdict(list), defaultdict(list), {}

    def sumar(i, lits):
        lits = list(dict.fromkeys(lits))
        base[i] = lits
        id_de[tuple(sorted(lits))].append(i)
        if len(lits) == 1:
            unidades[i] = lits[0]
        for l in lits[:2]:
            mira[l].append(i)

    for i, c in enumerate(cl, 1):
        sumar(i, c)
    usa, sigue = {}, len(cl)
    for paso in pasos:
        borra = paso.startswith("d ")
        lits = [int(v) for v in paso.split()[borra:-1]]
        if borra:
            # Se conservan las unitarias: borrarlas no ayuda y puede quitar justificaciones.
            if len(lits) > 1 and id_de[tuple(sorted(lits))]:
                i = id_de[tuple(sorted(lits))].pop()
                del base[i]
            continue
        valor, por, orden, choque = {}, {}, [], None
        for l in lits:
            valor[-l], valor[l] = True, False
        cola = [-l for l in lits]
        for i, l in unidades.items():
            if valor.get(l) is False:
                choque = i
                break
            if l not in valor:
                valor[l], valor[-l] = True, False
                por[l] = i
                orden.append(l)
                cola.append(l)
        while cola and choque is None:
            falso, k = -cola.pop(), 0
            lista = mira[falso]
            while k < len(lista):
                i = lista[k]
                c = base.get(i)
                if c is None:
                    lista[k] = lista[-1]
                    lista.pop()
                    continue
                if len(c) > 1:
                    if c[0] == falso:
                        c[0], c[1] = c[1], c[0]
                    if valor.get(c[0]) is not True:
                        for q in range(2, len(c)):
                            if valor.get(c[q]) is not False:
                                c[1], c[q] = c[q], c[1]
                                mira[c[1]].append(i)
                                lista[k] = lista[-1]
                                lista.pop()
                                break
                        else:
                            if valor.get(c[0]) is False:
                                choque = i
                                break
                            valor[c[0]], valor[-c[0]] = True, False
                            por[c[0]] = i
                            orden.append(c[0])
                            cola.append(c[0])
                            k += 1
                        continue
                elif valor.get(c[0]) is False:
                    choque = i
                    break
                k += 1
        if choque is None:
            raise ValueError("un paso no se justifica solo")
        # Solo las clausulas que llevan al choque, en el orden en que se usan.
        hacen_falta, pistas = {-l for l in base[choque]}, [choque]
        for l in reversed(orden):
            if l in hacen_falta:
                pistas.append(por[l])
                hacen_falta |= {-q for q in base[por[l]] if q != l}
        sigue += 1
        usa[sigue] = (lits, pistas[::-1])
        if not lits:
            break
        sumar(sigue, lits)
    # De atras para adelante, quedan solo los pasos que sirven.
    sirven = {sigue}
    for i in range(sigue, len(cl), -1):
        if i in sirven:
            sirven |= set(usa[i][1])
    nuevo = {i: i for i in range(1, len(cl) + 1)}
    lineas = []
    for i in range(len(cl) + 1, sigue + 1):
        if i in sirven:
            nuevo[i] = len(cl) + len(lineas) + 1
            lits, pistas = usa[i]
            lineas.append(" ".join(map(str, [nuevo[i], *lits, 0, *(nuevo[p] for p in pistas), 0])))
    return "\n".join(lineas) + "\n"


def guardar(ruta, texto):
    ruta.write_bytes(lzma.compress(texto.encode("ascii"), preset=9 | lzma.PRESET_EXTREME))


def entero(tabla):
    return sum(1 << t for t, v in enumerate(tabla) if v)


def frase(texto, letras, bits):
    """Las tablas que convierten cada posicion de la frase en el numero de su letra."""
    return {f"n{h}": entero(letras.index(l) >> h & 1 for l in texto) for h in range(bits)}


CIRCUITOS = {
    "sumador": (("a", "b", "k"), {"s": entero(bin(t).count("1") & 1 for t in range(8)), "c": entero(bin(t).count("1") > 1 for t in range(8))},
                5, ["2*c + s = a + b + k", "minimo"], "Suma tres bits: a, b y lo que viene de la columna anterior."),
    "multiplicador": (("a0", "a1", "b0", "b1"), {f"p{h}": entero((t & 3) * (t >> 2) >> h & 1 for t in range(16)) for h in range(4)},
                      7, ["p0 + 2*p1 + 4*p2 + 8*p3 = a0*b0 + 2*a1*b0 + 2*a0*b1 + 4*a1*b1", "minimo"], "Multiplica dos numeros de dos bits."),
    "cuatro": (("a", "b", "c", "d"), {f"n{h}": entero(bin(t).count("1") >> h & 1 for t in range(16)) for h in range(3)},
               9, ["n0 + 2*n1 + 4*n2 = a + b + c + d", "minimo"], "Cuenta cuantos de cuatro bits estan prendidos."),
    "contador": (("a", "b", "c", "d", "e"), {f"n{h}": entero(bin(t).count("1") >> h & 1 for t in range(32)) for h in range(3)},
                 11, ["n0 + 2*n1 + 4*n2 = a + b + c + d + e"],
                 "Cuenta cuantos bits estan prendidos. Con sumadores comunes hacen falta 12 piezas. No demostramos que 11 sea el minimo."),
}
for lengua, texto, letras, r in (("es", "no entiendo nada", "nbcfdgeahlmr iot", 10), ("en", "i cannot read me", "ice bftgdmarhjon", 7)):
    CIRCUITOS[f"frase-{lengua}"] = (("t0", "t1", "t2", "t3"), frase(texto, letras, 4), r, [f'dice "{texto}" con "{letras}"'],
                                    "Recibe una posicion y entrega el numero de la letra que va ahi. No demostramos que sea el minimo.")


def main():
    aqui = Path(__file__).resolve().parent
    (aqui / "pruebas").mkdir(exist_ok=True)
    for nombre in sys.argv[1:] or CIRCUITOS:
        entradas, salidas, r, afirma, nota = CIRCUITOS[nombre]
        c = proponer(entradas, salidas, r)
        dibujo = "\n".join("    " + f for f in circuito.dibujar(c).split("\n"))
        (aqui / f"{nombre}.zarpa").write_text("\n".join([f"; {nota}", f"circuito {nombre}", "", dibujo, "", *(f"afirma {a}" for a in afirma), ""]), "ascii", newline="\n")
        if "minimo" in afirma:
            for k in range(1, r):
                guardar(aqui / "pruebas" / f"{nombre}-{k}.lrat.xz", demostrar(minimo.clausulas(len(entradas), [t for _, t in sorted(salidas.items())], k)[0]))
        print(nombre, "listo")


if __name__ == "__main__":
    main()
