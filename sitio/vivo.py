"""Hace funcionar un circuito dibujado en ASCII usando solo CSS.

Cada cable es una variable que vale 0 o 1. Cada pieza es una cuenta con sus dos cables:
    &  a*b      |  a + b - a*b      ^  a + b - 2*a*b      >  a*(1 - b)
El navegador hace esas cuentas. El HTML solo tiene el dibujo.
"""
import html
import sys
from functools import cache
from pathlib import Path

SILICIO = Path(__file__).resolve().parent.parent / "silicio"
sys.path.append(str(SILICIO))
import circuito  # noqa: E402
import verificar  # noqa: E402

CUENTA = {"&": "{a}*{b}", "|": "{a} + {b} - {a}*{b}", "^": "{a} + {b} - 2*{a}*{b}", ">": "{a}*(1 - {b})"}


@cache
def abrir(nombre):
    """El circuito, solo si pasa la verificacion completa."""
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
    """La cuenta que junta las salidas en un numero."""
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


def css_banco(c, clase, letra, pesos):
    """Un circuito con interruptores (#e0, #e1... seguidos de su letra) y su resultado en numeros."""
    entradas = "".join(f".{clase}:has(#{letra}e{i}:checked){{--{letra}{i}:1}}" for i in range(len(c.entradas)))
    return (variables(c, letra) + f".{clase}{{{cuentas(c, letra)}}}" + entradas + prende(c, letra)
            + f".{clase} .total::before{{counter-reset:n {numero(c, letra, pesos)};content:counter(n)}}")


def css_frase(c, letras):
    """Cada lugar vacio sabe solo en que posicion esta. La letra sale del circuito."""
    n = len(c.entradas)
    simbolos = " ".join(f'"{x}"' if x != " " else '"\\a0"' for x in letras)
    # Los lugares cuya posicion tiene prendido el bit i.
    def bit(i):
        p = 1 << i
        return ",".join(f":nth-child({2 * p}n + {k})" for k in range(p + 1, 2 * p + 1))
    lugar = "".join(f".frase i:is({bit(i)}){{--f{i}:1}}.dice:has(.frase i:is({bit(i)}):hover) .plano{{--f{i}:1}}" for i in range(n))
    return (variables(c, "f") + f".frase i,.dice .plano{{{cuentas(c, 'f')}}}.dice:not(:has(.frase i:hover)) .plano{{--f0:1;--f2:1}}" + lugar
            + prende(c, "f") + f"@counter-style letra{{system:fixed 0;symbols:{simbolos}}}"
            + f".frase i::before{{counter-reset:n {numero(c, 'f', {s: 1 << i for i, (s, _) in enumerate(c.salidas)})};content:counter(n,letra)}}")


# Una libreta de un solo uso (Vernam, 1919). La clave se saco al azar, se uso una vez y no esta en este repositorio.
# Con 32 signos, toda clave da un texto valido: por eso el texto cifrado contiene todas las palabras de ocho letras.
SIGNOS = "abcdefghijklmnopqrstuvwxyz .,?!-"
CIFRADO = "!cpm.nf-"
BITS = 5


def css_cifra(muestras):
    """La clave se marca a mano: el HTML nunca la tiene. muestras son palabras falsas, cada una con su clave."""
    c, _, _ = abrir("cifra")
    if any(s != "^" for s, _, _ in c.piezas) or len(c.piezas) != BITS:
        raise verificar.Error("la pagina descifra con cinco piezas [^]")
    o = lambda a, b: f"calc({CUENTA['^'].format(a=f'var(--{a})', b=f'var(--{b})')})"
    bits = lambda n, v: ";".join(f"--{v}{b}:1" for b in range(BITS) if n >> b & 1)
    reglas = [f'@property --{v}{b}{{syntax:"<integer>";inherits:true;initial-value:0}}' for v in "cptkm" for b in range(BITS)]
    reglas.append(".col{" + ";".join(f"--k{b}:{o(f'p{b}', f't{b}')};--m{b}:{o(f'c{b}', f'k{b}')}" for b in range(BITS)) + "}")
    reglas += [f".col:has(.t{b}:checked){{--t{b}:1}}.t{b}+label{{--v:var(--k{b})}}" for b in range(BITS)]
    for j, x in enumerate(CIFRADO, 1):
        n = SIGNOS.index(x)
        reglas.append(f".col:nth-child({j}){{{bits(n, 'c')}}}")
        for q, palabra in enumerate(muestras, 1):
            reglas.append(f".caja:has(#q{q}:checked) .col:nth-child({j}){{{bits(n ^ SIGNOS.index(palabra[j - 1]), 'p')}}}")
    numero_ = " + ".join(f"{1 << b}*var(--m{b})" for b in range(BITS))
    simbolos = " ".join(f'"{x}"' if x != " " else '"\\a0"' for x in SIGNOS)
    reglas.append(f'@counter-style signo{{system:fixed 0;symbols:{simbolos}}}@counter-style marca{{system:fixed 0;symbols:"\\a0" "x"}}'
                  f".col i::before{{counter-reset:n calc({numero_});content:counter(n,signo)}}"
                  '.col input+label::before,.col input:checked+label::before{counter-reset:v var(--v);content:"[" counter(v,marca) "]"}')
    return "".join(reglas)


def columnas(nombre):
    """Ocho lugares vacios, cada uno con los cinco interruptores de su clave."""
    return "".join('<div class="col"><i></i>' + "".join(
        f'<input type="checkbox" class="t{b}" id="k{j}{b}" aria-label="{nombre} {j}, {1 << b}"><label for="k{j}{b}"></label>'
        for b in reversed(range(BITS))) + "</div>" for j in range(1, len(CIFRADO) + 1))
