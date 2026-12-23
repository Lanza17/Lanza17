"""Hace funcionar un circuito dibujado en ASCII usando solo CSS.

Cada cable es una variable que vale 0 o 1. Cada pieza es una cuenta con sus dos cables:
    &  a*b      |  a + b - a*b      ^  a + b - 2*a*b      >  a*(1 - b)
El navegador hace esas cuentas. El HTML solo tiene el dibujo.
"""
import html
import sys
from pathlib import Path

SILICIO = Path(__file__).resolve().parent.parent / "silicio"
sys.path.append(str(SILICIO))
import circuito  # noqa: E402
import verificar  # noqa: E402

CUENTA = {"&": "{a}*{b}", "|": "{a} + {b} - {a}*{b}", "^": "{a} + {b} - 2*{a}*{b}", ">": "{a}*(1 - {b})"}


def abrir(nombre):
    """El circuito, solo si pasa la verificación completa."""
    ruta = SILICIO / f"{nombre}.zarpa"
    informe = verificar.verificar(ruta)
    c, afirma = verificar.abrir(ruta.read_text("ascii"))
    return c, afirma, informe


def variables(c, letra):
    """Declara cada cable como un entero que arranca en 0."""
    return "".join(f'@property --{letra}{i}{{syntax:"<integer>";inherits:true;initial-value:0}}'
                   for i in range(len(c.entradas) + len(c.piezas)))


def cuentas(c, letra):
    v = "var(--{}{})".format
    return ";".join(f"--{letra}{i}:calc({CUENTA[s].format(a=v(letra, a), b=v(letra, b))})"
                    for i, (s, a, b) in enumerate(c.piezas, len(c.entradas)))


def numero(c, letra, pesos):
    """La cuenta que junta las salidas en un número."""
    return "calc(" + " + ".join(f"{pesos[s]}*var(--{letra}{w})" for s, w in c.salidas) + ")"


def plano(c, letra):
    """El dibujo, con cada tramo marcado con su cable. Devuelve (html, columnas)."""
    texto, dueno = circuito.dibujar(c, con_cables=True)
    filas = []
    for f, fila in enumerate(texto.split("\n")):
        partes, x = [], 0
        while x < len(fila):
            w, y = dueno.get((f, x)), x
            while y < len(fila) and dueno.get((f, y)) == w:
                y += 1
            trozo = html.escape(fila[x:y])
            partes.append(trozo if w is None else f'<b class="{letra}{w}">{trozo}</b>')
            x = y
        filas.append("".join(partes))
    return "\n".join(filas), max(map(len, texto.split("\n")))


def prende(c, letra):
    return "".join(f".{letra}{i}{{opacity:calc(.38 + .62*var(--{letra}{i}))}}" for i in range(len(c.entradas) + len(c.piezas)))


def css_suma(c):
    entradas = "".join(f".suma:has(#e{i}:checked){{--s{i}:1}}" for i in range(len(c.entradas)))
    return (variables(c, "s") + f".suma{{{cuentas(c, 's')}}}" + entradas + prende(c, "s")
            + f".total::before{{counter-reset:n {numero(c, 's', {'s': 1, 'c': 2})};content:counter(n)}}")


def css_frase(c, letras):
    """Cada lugar vacío sabe solo en qué posición está. La letra sale del circuito."""
    n = len(c.entradas)
    simbolos = " ".join(f'"{x}"' if x != " " else '"\\a0"' for x in letras)
    # Los lugares cuya posición tiene prendido el bit i.
    def bit(i):
        p = 1 << i
        return ",".join(f":nth-child({2 * p}n + {k})" for k in range(p + 1, 2 * p + 1))
    lugar = "".join(f".frase i:is({bit(i)}){{--f{i}:1}}.dice:has(.frase i:is({bit(i)}):hover) .plano{{--f{i}:1}}" for i in range(n))
    return (variables(c, "f") + f".frase i,.dice .plano{{{cuentas(c, 'f')}}}.dice:not(:has(.frase i:hover)) .plano{{--f0:1;--f2:1}}" + lugar
            + prende(c, "f") + f"@counter-style letra{{system:fixed 0;symbols:{simbolos}}}"
            + f".frase i::before{{counter-reset:n {numero(c, 'f', {s: 1 << i for i, (s, _) in enumerate(c.salidas)})};content:counter(n,letra)}}")
