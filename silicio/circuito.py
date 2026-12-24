"""Lee y dibuja circuitos en ASCII. No usa nada fuera de Python.

  -  |    cable                 [&]  las dos            a * b
  +       cables unidos         [|]  al menos una       a + b - a*b
  )       cables que se cruzan  [^]  una sola           a + b - 2*a*b
                                [>]  izquierda sin la otra   a * (1 - b)

Cada pieza recibe un cable por la izquierda y otro por arriba, y entrega por la derecha.
Un nombre a la izquierda de un cable es una entrada; a la derecha, una salida.
"""
import re
from dataclasses import dataclass

# Valor de cada pieza para (izquierda, arriba) = (0,0) (1,0) (0,1) (1,1).
PIEZAS = {"&": (0, 0, 0, 1), "|": (0, 1, 1, 1), "^": (0, 1, 1, 0), ">": (0, 1, 0, 0)}
IZQ, DER, ARR, ABA = (0, -1), (0, 1), (-1, 0), (1, 0)
PUNTAS = {"-": (IZQ, DER), "|": (ARR, ABA), "+": (IZQ, DER, ARR, ABA), ")": (IZQ, DER, ARR, ABA)}


class Error(Exception):
    pass


@dataclass(frozen=True)
class Circuito:
    entradas: tuple   # nombres; el cable i es la entrada i
    piezas: tuple     # (signo, izquierda, arriba); la pieza i maneja el cable len(entradas) + i
    salidas: tuple    # (nombre, cable), por orden alfabetico

    def __post_init__(self):
        for i, (signo, a, b) in enumerate(self.piezas, len(self.entradas)):
            if signo not in PIEZAS or not (0 <= a < i and 0 <= b < i):
                raise Error(f"la pieza {i} no se puede armar")

    def tablas(self):
        """La tabla completa de cada cable: el bit t es su valor en el caso t."""
        n = len(self.entradas)
        if n > 20:
            raise Error("con mas de 20 entradas no se prueban todos los casos")
        todo = (1 << (1 << n)) - 1
        cables = [sum(1 << t for t in range(1 << n) if t >> i & 1) for i in range(n)]
        for signo, a, b in self.piezas:
            a, b = cables[a], cables[b]
            cables.append({"&": a & b, "|": a | b, "^": a ^ b, ">": a & (todo ^ b)}[signo])
        return cables

    def salida(self):
        cables = self.tablas()
        return {nombre: cables[c] for nombre, c in self.salidas}


def leer(dibujo):
    """Del dibujo al circuito. Todo cable suelto, corto o en circulo es un error."""
    filas = dibujo.split("\n")
    ancho = max(map(len, filas))
    m = [f.ljust(ancho) for f in filas]
    ver = lambda f, c: m[f][c] if 0 <= f < len(m) and 0 <= c < ancho else " "
    lugar = lambda f, c: f"fila {f + 1}, columna {c + 1}"
    padre, tapado, manejan, usan, piezas = {}, set(), {}, {}, []

    def raiz(x):
        while padre.setdefault(x, x) != x:
            x = padre[x]
        return x

    for f, fila in enumerate(m):
        for p in re.finditer(r"\[(.)\]", fila):
            if p[1] not in PIEZAS:
                raise Error(f"{lugar(f, p.start())}: no conozco la pieza [{p[1]}]")
            c = p.start()
            tapado |= {(f, c), (f, c + 1), (f, c + 2)}
            piezas.append((p[1], f, c))
    nombres = []
    for f, fila in enumerate(m):
        for p in re.finditer(r"[a-z][a-z0-9]*", fila):
            tapado |= {(f, c) for c in range(*p.span())}
            nombres.append((p[0], f, p.start(), p.end() - 1))
    for f, fila in enumerate(m):
        for c, x in enumerate(fila):
            if x != " " and (f, c) not in tapado and x not in PUNTAS:
                raise Error(f"{lugar(f, c)}: no conozco el signo {x!r}")

    cable = lambda f, c: ver(f, c) in PUNTAS and (f, c) not in tapado
    toca = lambda f, c, d: cable(f, c) and d in PUNTAS[ver(f, c)]
    enchufes = set()

    def enchufar(f, c, d, donde, quien):
        """Conecta la punta d del cable (f, c) a una pieza o un nombre."""
        enchufes.add((f, c, d))
        donde.setdefault((f, c, d), []).append(quien)

    entradas, salidas = [], []
    for nombre, f, a, b in nombres:
        der, izq = toca(f, b + 2, IZQ) and ver(f, b + 1) == " ", toca(f, a - 2, DER) and ver(f, a - 1) == " "
        if der == izq:
            raise Error(f"{lugar(f, a)}: {nombre} tiene que tocar un solo cable, con un espacio en el medio")
        if der:
            entradas.append(nombre)
            enchufar(f, b + 2, IZQ, manejan, ("entrada", nombre))
        else:
            salidas.append(nombre)
            enchufar(f, a - 2, DER, usan, ("salida", nombre))
    for lista in (entradas, salidas):
        if len(set(lista)) != len(lista):
            raise Error("hay un nombre repetido")
    for k, (_, f, c) in enumerate(piezas):
        for (g, h, d), donde, quien in (((f, c - 1, DER), usan, ("izquierda", k)), ((f - 1, c + 1, ABA), usan, ("arriba", k)),
                                        ((f, c + 3, IZQ), manejan, ("pieza", k))):
            if not toca(g, h, d):
                raise Error(f"{lugar(f, c)}: a la pieza le falta el cable de {'salida' if donde is manejan else quien[0]}")
            enchufar(g, h, d, donde, quien)

    for f in range(len(m)):
        for c in range(ancho):
            if not cable(f, c):
                continue
            unidas = []
            for d in PUNTAS[ver(f, c)]:
                vecino = (f + d[0], c + d[1])
                contra = (-d[0], -d[1])
                if toca(*vecino, contra):
                    padre[raiz((f, c, d))] = raiz((*vecino, contra))
                elif (f, c, d) not in enchufes:
                    if ver(f, c) == "+":
                        continue
                    raise Error(f"{lugar(f, c)}: cable suelto")
                unidas.append((f, c, d))
            if ver(f, c) == "+" and len(unidas) < 2:
                raise Error(f"{lugar(f, c)}: union suelta")
            grupos = ((IZQ, DER), (ARR, ABA)) if ver(f, c) == ")" else (PUNTAS[ver(f, c)],)
            for g in grupos:
                puntas = [u for u in unidas if u[2] in g]
                for u in puntas[1:]:
                    padre[raiz(u)] = raiz(puntas[0])

    fuente = {}
    for punta, quienes in manejan.items():
        for q in quienes:
            if raiz(punta) in fuente:
                raise Error(f"cortocircuito: {fuente[raiz(punta)][1]} y {q[1]} manejan el mismo cable")
            fuente[raiz(punta)] = q
    llega = {}
    for punta, quienes in usan.items():
        if raiz(punta) not in fuente:
            raise Error(f"{lugar(punta[0], punta[1])}: a este cable no le llega nada")
        for q in quienes:
            llega[q] = fuente[raiz(punta)]

    # Se numeran las piezas en orden: cada una despues de las que necesita.
    numero = {("entrada", n): i for i, n in enumerate(entradas)}
    armadas, faltan = [], list(range(len(piezas)))
    while faltan:
        k = next((k for k in faltan if llega["izquierda", k] in numero and llega["arriba", k] in numero), None)
        if k is None:
            raise Error("hay piezas que se esperan en circulo")
        faltan.remove(k)
        numero["pieza", k] = len(entradas) + len(armadas)
        armadas.append((piezas[k][0], numero[llega["izquierda", k]], numero[llega["arriba", k]]))
    return Circuito(tuple(entradas), tuple(armadas), tuple((s, numero[llega["salida", s]]) for s in sorted(salidas)))


def dibujar(c, con_cables=False):
    """Del circuito al dibujo, en escalera. Con con_cables, tambien dice que cable pasa por cada lugar."""
    n = len(c.entradas)
    margen = max(map(len, c.entradas)) + 3
    columna = [margen + 2 * i for i in range(n)] + [margen + 2 * n + 1 + 6 * i + 5 for i in range(len(c.piezas))]
    nace = list(range(n)) + [n + 2 * i + 1 for i in range(len(c.piezas))]
    muere = nace[:]
    for i, (_, a, b) in enumerate(c.piezas):
        muere[a], muere[b] = max(muere[a], n + 2 * i + 1), max(muere[b], n + 2 * i)
    sale = {w: nombre for nombre, w in c.salidas}
    if len(sale) != len(c.salidas) or any(w < n for w in sale):
        raise Error("para dibujarlo, cada salida tiene que venir de una pieza distinta")
    if any(muere[w] == nace[w] for w in range(n)):
        raise Error("para dibujarlo, toda entrada se tiene que usar")
    borde = columna[-1] + 2
    alto = n + 2 * len(c.piezas)
    hoja, dueno = [[" "] * (borde + 8) for _ in range(alto)], {}

    def poner(f, x, signo, w):
        hoja[f][x] = signo
        dueno[f, x] = w

    def tirar(f, desde, hasta, w):
        for x in range(desde, hasta):
            poner(f, x, ")" if hoja[f][x] == "|" else "-", w)

    for w, x in enumerate(columna):
        for f in range(nace[w] + 1, muere[w] + 1):
            poner(f, x, "|", w)
    for w, nombre in enumerate(c.entradas):
        hoja[w][:len(nombre)] = nombre
        dueno.update({(w, x): w for x in range(len(nombre))})
        tirar(w, len(nombre) + 1, columna[w], w)
        poner(w, columna[w], "+", w)
    for i, (signo, a, b) in enumerate(c.piezas):
        f, w = n + 2 * i, n + i
        x = columna[w] - 4
        for g, cable, hasta in ((f, b, x), (f + 1, a, x - 1)):
            tirar(g, columna[cable], hasta, cable)
            poner(g, columna[cable], "+", cable)
        poner(f, x, "+", b)
        for d, s in enumerate(f"[{signo}]"):
            poner(f + 1, x - 1 + d, s, w)
        fin = borde if w in sale else columna[w]
        tirar(f + 1, x + 2, fin, w)
        if muere[w] > nace[w]:
            poner(f + 1, columna[w], "+", w)
        if w in sale:
            for d, s in enumerate(sale[w]):
                poner(f + 1, borde + 1 + d, s, w)
    texto = "\n".join("".join(f).rstrip() for f in hoja)
    return (texto, dueno) if con_cables else texto


def verilog(c, nombre):
    """El mismo circuito en Verilog, para las herramientas que fabrican chips."""
    w = [*c.entradas, *(f"p{i}" for i in range(len(c.piezas)))]
    out = [f"module {nombre}(input {', '.join(c.entradas)}, output {', '.join(s for s, _ in c.salidas)});"]
    for i, (signo, a, b) in enumerate(c.piezas):
        out.append(f"  wire p{i} = {w[a]} {'& ~' if signo == '>' else signo + ' '}{w[b]};")
    return "\n".join(out + [f"  assign {s} = {w[k]};" for s, k in c.salidas] + ["endmodule", ""])


if __name__ == "__main__":
    import sys
    from pathlib import Path

    import verificar
    if len(sys.argv) != 2:
        sys.exit("Uso: python circuito.py sumador.zarpa > sumador.v")
    ruta = Path(sys.argv[1])
    print(verilog(verificar.abrir(ruta.read_text("ascii"))[0], ruta.stem.replace("-", "_")), end="")
