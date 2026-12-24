"""Revisa cada circuito y cada demostracion sin confiar en quien los propuso. No usa nada fuera de Python.

  python verificar.py                 todos los circuitos
  python verificar.py sumador.zarpa   uno solo
"""
import lzma
import re
import sys
from pathlib import Path

import circuito
import minimo

AQUI = Path(__file__).resolve().parent
Error = circuito.Error


def revisar(clausulas, demostracion):
    """Comprueba, paso por paso, que las clausulas se contradicen. Devuelve cuantos pasos hubo.

    Cada paso agrega una clausula y dice que clausulas anteriores la obligan. Se supone lo contrario
    y se siguen esas pistas: cada una tiene que forzar un valor y la ultima tiene que chocar.
    """
    saben = dict(enumerate(clausulas, 1))
    pasos = 0
    for linea in demostracion.splitlines():
        numeros = [int(x) for x in linea.split()]
        corte = numeros.index(0, 1)
        i, nueva, pistas = numeros[0], numeros[1:corte], numeros[corte + 1:-1]
        if i in saben or numeros[-1] != 0:
            raise Error(f"paso {i}: mal escrito")
        cierto = {-l for l in nueva}
        for n, p in enumerate(pistas, 1):
            if p not in saben:
                raise Error(f"paso {i}: la pista {p} no existe")
            quedan = {l for l in saben[p] if -l not in cierto}
            if not quedan:
                if n < len(pistas):
                    raise Error(f"paso {i}: sobran pistas")
                break
            if len(quedan) > 1:
                raise Error(f"paso {i}: la pista {p} no alcanza")
            cierto |= quedan
        else:
            raise Error(f"paso {i}: no llega a una contradiccion")
        saben[i] = nueva
        pasos += 1
        if not nueva:
            return pasos
    raise Error("la demostracion no termina")


def valor(cuenta, bits):
    """Cuentas con sumas, productos, numeros y nombres: 2*c + s"""
    if not re.fullmatch(r"\s*\w+(\s*[*+]\s*\w+)*\s*", cuenta):
        raise Error(f"no entiendo la cuenta {cuenta.strip()!r}")
    total = 0
    for termino in cuenta.split("+"):
        parcial = 1
        for x in termino.split("*"):
            x = x.strip()
            if not x.isdigit() and x not in bits:
                raise Error(f"no conozco {x}")
            parcial *= int(x) if x.isdigit() else bits[x]
        total += parcial
    return total


def casos(c):
    """Todos los casos posibles, con el valor de cada entrada y cada salida."""
    cables = c.tablas()
    for t in range(1 << len(c.entradas)):
        yield t, {**{n: t >> i & 1 for i, n in enumerate(c.entradas)}, **{s: cables[w] >> t & 1 for s, w in c.salidas}}


def abrir(texto):
    """Separa un programa en su dibujo y sus afirmaciones."""
    dibujo, afirma = [], []
    for linea in texto.split("\n"):
        if linea.startswith("afirma "):
            afirma.append(linea[7:].strip())
        elif linea.startswith("    ") or not linea.strip():
            dibujo.append(linea)
        elif not linea.startswith((";", "circuito ")):
            raise Error(f"no conozco la orden {linea.split()[0]}")
    if not afirma:
        raise Error("el circuito no afirma nada")
    return circuito.leer("\n".join(dibujo)), afirma


def cumple(c, afirmacion):
    """None si vale en todos los casos; si no, el primer caso que la rompe."""
    if m := re.fullmatch(r'dice "([^"]+)" con "([^"]+)"', afirmacion):
        frase, letras = m.groups()
        if len(frase) != 1 << len(c.entradas) or len(set(letras)) != len(letras):
            raise Error("la frase no ocupa todos los casos, o hay una letra repetida")
        for t, bits in casos(c):
            k = sum(bits[s] << i for i, (s, _) in enumerate(c.salidas))
            if k >= len(letras) or letras[k] != frase[t]:
                return bits
        return None
    if afirmacion.count("=") != 1:
        raise Error(f"no entiendo la promesa {afirmacion!r}")
    a, b = afirmacion.split("=")
    return next((bits for _, bits in casos(c) if valor(a, bits) != valor(b, bits)), None)


def secreto(c, prefijo):
    """Secreto perfecto (Shannon, 1949): con una clave al azar, lo que sale no depende del mensaje.

    Para cada mensaje se prueban todas las claves y se cuenta cuantas dan cada resultado.
    Las cuentas tienen que ser iguales para todos los mensajes: ver el resultado no dice nada.
    """
    clave = [n for n in c.entradas if n.startswith(prefijo)]
    if not clave or len(clave) == len(c.entradas):
        raise Error("hace falta una clave y un mensaje")
    por_mensaje = {}
    for _, bits in casos(c):
        mensaje = tuple(bits[n] for n in c.entradas if n not in clave)
        sale = tuple(bits[s] for s, _ in c.salidas)
        cuenta = por_mensaje.setdefault(mensaje, {})
        cuenta[sale] = cuenta.get(sale, 0) + 1
    primera, *otras = por_mensaje.values()
    return all(o == primera for o in otras)


def sin_pieza(c, i):
    """El circuito con la pieza i reemplazada por un cable: por el de la izquierda y por el de arriba."""
    n = len(c.entradas)
    for queda in c.piezas[i][1:]:
        va = lambda w: queda if w == n + i else w - (w > n + i)
        yield circuito.Circuito(c.entradas, tuple((s, va(a), va(b)) for j, (s, a, b) in enumerate(c.piezas) if j != i),
                                tuple((s, va(w)) for s, w in c.salidas))


def verificar(ruta, pruebas=AQUI / "pruebas"):
    texto = ruta.read_text("ascii")
    c, afirma = abrir(texto)
    informe = [f"{len(c.piezas)} piezas"]
    claves = [a.split()[1] for a in afirma if re.fullmatch(r"secreto [a-z]+", a)]
    cuentas = [a for a in afirma if a != "minimo" and not a.startswith("secreto ")]
    if not cuentas:
        raise Error("falta decir que calcula")
    for a in cuentas:
        if mal := cumple(c, a):
            raise Error(f"{a}: falla con {', '.join(f'{k}={v}' for k, v in mal.items())}")
    informe.append(f"correcto en los {1 << len(c.entradas)} casos")
    ataques = 0
    for i in range(len(c.piezas)):
        for roto in sin_pieza(c, i):
            if all(cumple(roto, a) is None for a in cuentas):
                raise Error(f"la pieza {i + 1} sobra")
            ataques += 1
    informe.append(f"{ataques} ataques detectados")
    for k in claves:
        if not secreto(c, k):
            raise Error(f"lo que sale da pistas del mensaje aunque no se sepa {k}")
        informe.append("sin la clave no da pistas")
    if "minimo" in afirma:
        # La cuenta tiene que fijar las salidas: si dejara elegir, el minimo podria ser otro.
        salidas = [t for _, t in sorted(c.salida().items())]
        for a in cuentas:
            unica(c, a)
        pasos = 0
        for r in range(1, len(c.piezas)):
            archivo = pruebas / f"{ruta.stem}-{r}.lrat.xz"
            if not archivo.exists():
                raise Error(f"dice que es minimo, pero falta demostrar que no alcanza con {r}")
            cl, _ = minimo.clausulas(len(c.entradas), salidas, r)
            pasos += revisar(cl, lzma.decompress(archivo.read_bytes()).decode("ascii"))
        informe.append(f"imposible con menos piezas, {pasos} pasos revisados")
    return informe


def unica(c, afirmacion):
    """Falla si para algun caso hay dos respuestas distintas que cumplen la cuenta."""
    a, b = afirmacion.split("=")
    nombres = [s for s, _ in c.salidas]
    for _, bits in casos(c):
        sirven = 0
        for k in range(1 << len(nombres)):
            otro = {**bits, **{s: k >> i & 1 for i, s in enumerate(nombres)}}
            sirven += valor(a, otro) == valor(b, otro)
        if sirven != 1:
            raise Error(f"{afirmacion}: no fija las salidas")


def main():
    rutas = [AQUI / a for a in sys.argv[1:]] or sorted(AQUI.glob("*.zarpa"))
    mal = 0
    for ruta in rutas:
        try:
            print(f"{ruta.stem:<14}{'; '.join(verificar(ruta))}.")
        except (Error, OSError, ValueError) as e:
            mal += 1
            print(f"{ruta.stem:<14}NO PASA: {e}")
    sys.exit(bool(mal))


if __name__ == "__main__":
    main()
