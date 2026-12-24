"""Zarpa: un lenguaje chico para escribir paginas que se atacan a si mismas.

Un programa .zarpa tiene tres clases de bloque:

  pagina    los textos de una pagina
  afirma    algo que la pagina promete, con las reglas que lo comprueban
  ataca     un cambio que tiene que romper una promesa

Si una promesa no tiene un ataque que la rompa, no compila. Si el ataque no la
rompe, tampoco. El programa es ASCII: las letras del espanol se escriben con una
barra, como \\'a, \\~n o \\?. Todo texto sale escapado: no se puede colar HTML.
"""
import gzip
import hashlib
import html
import re
import shlex
from html.parser import HTMLParser

LETRAS = {"\\'" + a: b for a, b in zip("aeiouAEIOU", "\u00e1\u00e9\u00ed\u00f3\u00fa\u00c1\u00c9\u00cd\u00d3\u00da")} | {"\\~n": "\u00f1", "\\~N": "\u00d1", "\\?": "\u00bf", "\\!": "\u00a1"}
VENENO = "--></style>\"'><script>1</script><img src=x onerror=1>"


class Error(Exception):
    """Un programa que no compila. Dice en que linea."""

    def __init__(self, linea, mensaje):
        super().__init__(f"linea {linea}: {mensaje}" if linea else mensaje)


def letras(crudo, linea):
    def letra(m):
        if m[0] not in LETRAS:
            raise Error(linea, f"no conozco la letra {m[0]}")
        return LETRAS[m[0]]
    return re.sub(r"\\['~]?.", letra, crudo.strip())


def texto(crudo, linea):
    return html.escape(letras(crudo, linea))


def leer(fuente):
    """Devuelve (paginas, afirmaciones, ataques)."""
    paginas, afirmaciones, ataques = {}, {}, []
    bloque = lista = None
    for n, cruda in enumerate(fuente.split("\n"), 1):
        if not cruda.isascii():
            raise Error(n, "hay un caracter fuera de ASCII")
        if not cruda.strip() or cruda.lstrip().startswith(";"):
            continue
        sangria, linea = len(cruda) - len(cruda.lstrip()), cruda.strip()
        if sangria == 0:
            orden, _, resto = linea.partition(" ")
            lista = None
            if orden == "pagina":
                if resto in paginas:
                    raise Error(n, f"la pagina {resto} esta repetida")
                bloque = paginas[resto] = {}
            elif orden == "afirma":
                nombre, _, dicho = resto.partition(" ")
                if nombre in afirmaciones:
                    raise Error(n, f"la afirmacion {nombre} esta repetida")
                bloque = []
                afirmaciones[nombre] = (n, dicho, bloque)
            elif orden == "ataca":
                bloque = None
                partes = shlex.split(resto)
                if len(partes) == 5 and partes[1] == "cambia" and partes[3] == "por":
                    ataques.append((n, partes[0], partes[2], letras(partes[4], n)))
                elif len(partes) == 3 and partes[1] == "ruido" and partes[2].isdigit():
                    ataques.append((n, partes[0], None, int(partes[2])))
                else:
                    raise Error(n, 'se escribe: ataca NOMBRE cambia "A" por "B", o ataca NOMBRE ruido BYTES')
            else:
                raise Error(n, f"no conozco la orden {orden}")
        elif isinstance(bloque, list):
            regla, *valores = shlex.split(linea)
            if regla not in REGLAS:
                raise Error(n, f"no conozco la regla {regla}")
            bloque.append((regla, valores))
        elif isinstance(bloque, dict):
            if linea.startswith("- "):
                if lista is None:
                    raise Error(n, "este renglon de lista no pertenece a ninguna clave")
                partes = tuple(texto(p, n) for p in linea[2:].split(" | "))
                if lista and isinstance(lista[0], tuple) != (len(partes) > 1):
                    raise Error(n, "la lista mezcla renglones distintos")
                lista.append(partes if len(partes) > 1 else partes[0])
                continue
            clave, dos_puntos, valor = linea.partition(":")
            if not dos_puntos or not re.fullmatch(r"[a-z0-9_]+", clave):
                raise Error(n, "esperaba clave: texto")
            if clave in bloque:
                raise Error(n, f"la clave {clave} esta repetida")
            lista = None if valor.strip() else []
            bloque[clave] = texto(valor, n) if valor.strip() else lista
        else:
            raise Error(n, "este renglon no pertenece a ningun bloque")
    if len({frozenset(p) for p in paginas.values()}) > 1:
        a, b = list(paginas.values())[:2]
        raise Error(0, f"las paginas no tienen las mismas claves: {', '.join(sorted(set(a) ^ set(b)))}")
    return paginas, afirmaciones, ataques


class Lector(HTMLParser):
    def __init__(self, pagina):
        super().__init__()
        self.etiquetas, self.atributos, self.ids, self.anclas = set(), set(), set(), set()
        self.feed(pagina)

    def handle_starttag(self, tag, attrs):
        self.etiquetas.add(tag)
        for clave, valor in attrs:
            self.atributos.add(clave)
            if clave == "id":
                self.ids.add(valor)
            if clave == "href" and valor.startswith("#"):
                self.anclas.add(valor[1:])


def comprimida(datos):
    return len(gzip.compress(datos, 6, mtime=0))


def dice_su_peso(pagina, datos):
    # Otra version de zlib puede variar unos bytes: se acepta 1 KB de diferencia.
    kb, gz = round(len(datos) / 1000), round(comprimida(datos) / 1000)
    return f">{kb} KB<" in pagina and any(f">{gz + d} KB<" in pagina for d in (-1, 0, 1))


REGLAS = {
    "prohibe-etiqueta": lambda v, p, d, h: not h.etiquetas & set(v),
    "prohibe-atributo": lambda v, p, d, h: not any(a.startswith(x) for a in h.atributos for x in v),
    "prohibe-texto": lambda v, p, d, h: not any(x in p for x in v),
    "exige-texto": lambda v, p, d, h: all(x in p for x in v),
    "exige-ascii": lambda v, p, d, h: d.isascii(),
    "exige-anclas": lambda v, p, d, h: h.anclas <= h.ids,
    "exige-peso-real": lambda v, p, d, h: dice_su_peso(p, d),
    "limita-comprimida": lambda v, p, d, h: comprimida(d) <= int(v[0]),
}


def rotas(afirmaciones, datos):
    """Nombres de las afirmaciones que estos bytes no cumplen."""
    pagina = datos.decode("utf-8", "replace")
    lector = Lector(pagina)
    return {nombre for nombre, (_, _, reglas) in afirmaciones.items()
            if not all(REGLAS[r](v, pagina, datos, lector) for r, v in reglas)}


def atacar(afirmaciones, ataques, paginas):
    """Exige que la pagina real cumpla todo y que cada ataque rompa lo que dice romper."""
    for nombre, (linea, _, reglas) in afirmaciones.items():
        if not reglas:
            raise Error(linea, f"{nombre} no tiene ninguna regla")
        if nombre not in {a[1] for a in ataques}:
            raise Error(linea, f"{nombre} es una promesa que nadie ataca")
    for ruta, datos in paginas.items():
        for nombre in sorted(rotas(afirmaciones, datos)):
            raise Error(afirmaciones[nombre][0], f"{ruta} no cumple {nombre}")
        for linea, nombre, viejo, nuevo in ataques:
            if nombre not in afirmaciones:
                raise Error(linea, f"ataca {nombre}, que nadie afirma")
            if viejo is None:
                atacada = datos + hashlib.shake_256(b"17").hexdigest(nuevo // 2).encode()  # casi no se comprime
            elif viejo.encode() not in datos:
                raise Error(linea, f"no encontre {viejo!r} en {ruta}")
            else:
                atacada = datos.replace(viejo.encode(), nuevo.encode(), 1)
            if nombre not in rotas(afirmaciones, atacada):
                raise Error(linea, f"el ataque no rompe {nombre} en {ruta}: la promesa no prueba nada")


def envenenar(pagina):
    """La misma pagina con HTML hostil en cada texto, como si alguien lo hubiera escrito en el programa."""
    malo = html.escape(VENENO)
    def v(x):
        return malo if isinstance(x, str) else [v(i) for i in x] if isinstance(x, list) else tuple(v(i) for i in x)
    return {clave: valor if clave == "oculto" else v(valor) for clave, valor in pagina.items()}
