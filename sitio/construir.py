"""Compila sitio.zarpa y arma el sitio en docs/. Si un ataque no rompe su promesa, no escribe nada.

  python construir.py              arma el sitio
  python construir.py --comprobar  lo arma en memoria y falla si docs/ no es identico

Mide lo que construye y escribe esas cifras en la pagina, asi el texto nunca
dice un numero que nadie comprobo.
"""
import gzip
import html
import re
import sys
from pathlib import Path
from urllib.parse import quote

import capas
import chip
import kilo
import leopardo
import manchas
import pelaje
import suena
import vivo
import zarpa

RAIZ = Path(__file__).resolve().parent
DESTINO = RAIZ / "docs"
CORREO = "agus.lanza.tae@gmail.com"
GITHUB = "https://github.com/Lanza17"
REPO = "https://github.com/Lanza17/Lanza17/"
X = "https://x.com/Lanza1717"
MUESTRA = ("nativa", "entera", "cifrada")  # las promesas de sitio.zarpa que se muestran en la pagina
SITIO = "https://lanza17.github.io/Lanza17/"  # cambiar aca si el sitio va a otro dominio
GIF = 1209186  # bytes de assets/ascii-hero.gif, en github.com/Lanza17/Lanza17
ANCHO = 40  # caracteres de cada barra
CIFRA = """\
clave ---+
         |
cifra --[^]-- letra
"""
MUESTRAS = {"es": ("silencio", "tormenta"), "en": ("snowfall", "patience")}  # palabras falsas para probar la cifra
PISTA = r"""
            .   :   .
-----------/    :    \-----------
         /             \
       /        :        \
     /          :          \
   /                         \
 /              :              \
"""
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]
FAVICON = ("data:image/svg+xml," + quote(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><path fill="#0b0906" d="M0 0h32v32H0z"/>'
    '<text x="16" y="24" text-anchor="middle" font-family="monospace" font-weight="700" font-size="24" fill="#f5a524">L</text></svg>'))


def kb(datos):
    return round(len(datos) / 1000)


def comprimir(texto):
    return gzip.compress(texto.encode(), 6, mtime=0)


def css():
    texto = re.sub(r"/\*.*?\*/", "", (RAIZ / "estilo.css").read_text(encoding="utf-8"), flags=re.S)
    return re.sub(r"\n\s*", "", texto)


CELDAS_X, CELDAS_Y = 16, 9


def fondo():
    """La grilla que detecta el mouse, el pelaje y la lente que deja ver el chip."""
    celdas = ("<u>" + "<b></b>" * CELDAS_X + "</u>") * CELDAS_Y
    piel = "<p><i></i><i></i><i></i><i></i></p>" * 3
    return (f'<div class="fondo" aria-hidden="true"><div class="celdas">{celdas}</div>'
            f'<div class="piel">{piel}</div><div class="lente"><div class="piel chip">{piel}</div></div></div>')


def css_fondo(oculto):
    x = "".join(f".celdas:has(b:nth-child({i + 1}):hover)~.lente{{--x:{(i + .5) / CELDAS_X * 100:.4g}vw}}" for i in range(CELDAS_X))
    y = "".join(f".celdas:has(u:nth-child({i + 1}):hover)~.lente{{--y:{(i + .5) / CELDAS_Y * 100:.4g}vh}}" for i in range(CELDAS_Y))
    lineas = (f'--raya:"{"-" * 200}";--esquina:"+{"-" * 200}";--lado:"|{chr(92)}A|' + f"{chr(92)}A|" * 58 + '";'
              f'--pads:"{"|| " * 90}";--laser:"{"-=+*#%@%#*+=" * 14}"')
    return f":root{{--piel:{pelaje.css()};--chip:{chip.css(oculto)};{lineas}}}{x}{y}"


def ascii_puro(texto):
    """Tildes y signos pasan a entidades: el archivo queda en ASCII y se lee igual."""
    return texto.encode("ascii", "xmlcharrefreplace").decode()


def retrato_en_codigo(t):
    """El leopardo como texto plano, para quien abra el codigo fuente."""
    glifos, _ = leopardo.state(1.1)
    filas = ["".join(leopardo.RAMP[g] for g in f).rstrip() for f in glifos[:, capas.IZQUIERDA:]]
    return "<!--\n" + "\n".join(filas).strip("\n") + f"\n\n{t['codigo']}\n{CORREO}\n-->"


def arte(clase, detalles, columnas, etiqueta):
    return (f'<div class="arte {clase}" role="img" aria-label="{html.escape(etiqueta)}">'
            f'<pre aria-hidden="true" style="--c:{columnas}"><i></i>{detalles}</pre></div>')


def muestra(fuente):
    """Un pedazo real de sitio.zarpa, sin retocar."""
    lineas = fuente.split("\n")
    trozos = []
    for nombre in MUESTRA:
        trozos.append("\n".join(x for x in lineas if x.startswith((f"afirma {nombre} ", f"ataca {nombre} "))
                                or (x.startswith("  ") and lineas[lineas.index(x) - 1].startswith(f"afirma {nombre} "))))
    texto = html.escape("\n\n".join(trozos))
    return '<pre class="codigo">' + re.sub(r"^(afirma|ataca)", r"<b>\1</b>", texto, flags=re.M) + "</pre>"


def marco(titulo, contenido, etiqueta="p"):
    return f'<div class="m"><{etiqueta} class="t">{titulo}</{etiqueta}><i></i>{contenido}<i></i></div>'


def barra(nombre, bytes_, numero):
    llenos = max(1, round(bytes_ / GIF * ANCHO))
    return (f'<li><p><span>{nombre}</span><strong>{numero(round(bytes_ / 1000))} KB</strong></p>'
            f'<span class="b" aria-hidden="true">[<span>{"#" * llenos}</span>{"." * (ANCHO - llenos)}]</span></li>')


def lista(pares):
    return "<dl>" + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in pares) + "</dl>"


def partitura(contador):
    """La melodia de /vivo/ sale del circuito: la altura de cada paso es la cantidad de unos del numero."""
    tablas = [tabla for _, tabla in sorted(contador.salida().items())]
    unos = [sum((tabla >> n & 1) << i for i, tabla in enumerate(tablas)) for n in range(32)]
    suena = [u % 2 or n % 4 == 0 for n, u in enumerate(unos)]
    return "\n".join(" ".join("<b>#</b>" if u == alto and s else "." for u, s in zip(unos, suena)) for alto in range(max(unos), -1, -1))


def chips(lang):
    """Los circuitos de la pagina en este idioma: su CSS, sus dibujos y sus cifras."""
    suma, _, informe = vivo.abrir("sumador")
    cuatro, _, informe_q = vivo.abrir("cuatro")

    def pasos(i):
        return int(re.search(r"(\d+) pasos", i[-1])[1])

    def llaves(c, letra):
        return "".join(f'<input type="checkbox" id="{letra}e{i}"{" checked" if i else ""}><label for="{letra}e{i}">{e}</label>' for i, e in enumerate(c.entradas))

    frase, afirma, _ = vivo.abrir(f"frase-{lang}")
    texto, letras = re.fullmatch(r'dice "(.+)" con "(.+)"', afirma[0]).groups()
    dibujos = {n: f'<pre class="plano" aria-hidden="true" style="--c:{ancho}">{dibujo}</pre>'
               for n, (dibujo, ancho) in (("suma", vivo.plano(suma, "s")), ("cuatro", vivo.plano(cuatro, "q")), ("frase", vivo.plano(frase, "f")))}
    contador, _, _ = vivo.abrir("contador")
    return dict(partitura=partitura(contador), css=vivo.css_banco(suma, "suma", "s", {"s": 1, "c": 2}) + vivo.css_banco(cuatro, "cuatro", "q", {"n0": 1, "n1": 2, "n2": 4})
                + vivo.css_frase(frase, letras) + vivo.css_cifra(MUESTRAS[lang]), **dibujos, lugares="<i></i>" * len(texto),
                entradas=llaves(suma, "s"), entradas_q=llaves(cuatro, "q"),
                cuenta=" + ".join(suma.entradas), cuenta_q=" + ".join(cuatro.entradas),
                cifras=dict(piezas=len(suma.piezas), menos=len(suma.piezas) - 1, piezas_f=len(frase.piezas),
                            piezas_v=len(contador.piezas), piezas_c=vivo.BITS,
                            piezas_q=len(cuatro.piezas), menos_q=len(cuatro.piezas) - 1,
                            pasos=pasos(informe), pasos_q=pasos(informe_q)))


def pagina(lang, t, leo, sello, cifras, codigo, chip):
    es = lang == "es"

    def numero(n):
        return f"{n:,}".replace(",", "." if es else ",")

    def f(texto):
        return texto.format(**{k: numero(v) if isinstance(v, int) else v for k, v in cifras.items()})

    numeros = iter(ROMANOS)

    def seccion(id_, nombre, titulo, texto, cuerpo, ficha="", codigo=""):
        """Una hoja del catalogo: a la izquierda el nombre y la ficha tecnica, a la derecha la pieza."""
        ficha = lista((f(a), f(b)) for a, b in t[ficha]) if ficha else ""
        enlace = f'<p><a href="{REPO}{codigo}" aria-label="{t["ver_codigo"]}: {nombre}">{t["ver_codigo"]}</a></p>' if codigo else ""
        return (f'<section id="{id_}" class="w hoja"><div class="riel"><p class="num"><span aria-hidden="true">{next(numeros)}</span>{nombre}</p>'
                f'{ficha}{enlace}</div><div><h2>{titulo}</h2><p class="baja">{f(texto)}</p>{cuerpo}</div></section>')

    def chip_(nombre, que, cuantas, contenido, abierto=""):
        return (f'<details name="chip"{abierto}><summary><b>{nombre}.zarpa</b><span>{que}</span><small>{f(cuantas)}</small></summary>'
                f'<div>{contenido}</div></details>')

    propia = SITIO if es else SITIO + "en/"
    correo = f"mailto:{CORREO}?subject={quote(html.unescape(t['asunto']))}"
    menu = "".join(f'<a href="#{a}">{b}</a>' for a, b in t["menu"])
    nombres = [a for a, _, _ in t["obras"]] + [b for a, b in t["menu"] if a != "obra"]
    obras = "".join(f'<li><span aria-hidden="true">{n}</span><h3><a href="#{a}">{x}</a></h3><p>{y}</p><strong>{f(z)}</strong></li>'
                    for n, a, (x, y, z) in zip(ROMANOS, ("caso", "vivo", "tuyo", "silicio", "ataque", "juego"), t["obras"]))
    barras = "".join(barra(n, b, numero) for n, b in zip(t["barras"], (GIF, cifras["svg_b"], cifras["leo_b"])))
    decisiones = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in t["decisiones"])
    pasos = "".join(f'<li><span>{i}</span><h3>{a}</h3><p>{b}</p><p><small>{t["recibis"]}</small>{c}</p></li>'
                    for i, (a, b, c) in enumerate(t["pasos"], 1))
    preguntas = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in t["preguntas"])
    opciones = "".join(f'<input type="radio" name="apuesta" id="a{i}"><label for="a{i}">{a}</label>'
                       for i, (a, _) in enumerate(t["apuestas"], 1))
    claves = "".join(f'<input type="radio" name="clave" id="q{i}"{"" if i else " checked"}><label for="q{i}">{x}</label>' for i, x in enumerate(t["claves"]))
    replicas = "".join(f'<span class="r{i}">{b}</span>' for i, (_, b) in enumerate(t["apuestas"], 1))
    return ascii_puro(f"""<!DOCTYPE html>
{retrato_en_codigo(t)}
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['titulo']}</title>
<meta name="description" content="{t['descripcion']}">
<meta name="author" content="Agust\u00edn Lanza">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#0b0906">
<link rel="canonical" href="{propia}">
<link rel="alternate" hreflang="es" href="{SITIO}">
<link rel="alternate" hreflang="en" href="{SITIO}en/">
<link rel="icon" href="{FAVICON}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{t['titulo']}">
<meta property="og:description" content="{t['descripcion']}">
<meta property="og:url" content="{propia}">
<meta property="og:image" content="{SITIO}tarjeta-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<style>{css()}.leo{{--t:{leo[0]}}}.sello{{--t:{sello[0]}}}{css_fondo(t['oculto'])}{chip['css']}</style>
</head>
<body>
{fondo()}
<a class="salto" href="#inicio">{t['saltar']}</a>
<header class="top w"><a href="#inicio">LANZA17</a><nav>{menu}</nav><a href="{'en/index.html' if es else '../index.html'}" hreflang="{'en' if es else 'es'}" lang="{'en' if es else 'es'}">{t['otro']}</a></header>
<main id="inicio">
<div class="hero w">
<div>
<h1>{" ".join(f"<span>{x}</span>" for x in t['h1'])}</h1>
<p class="intro">{t['intro']}</p>
<p class="cta"><a class="boton" href="{correo}">{t['cta']}</a><a href="#obra">{t['cta2']}</a></p>
</div>
<figure>{arte('leo', leo[1], capas.COLUMNAS, t['retrato'])}
<div class="cota" aria-hidden="true"><span>{cifras['columnas']} {t['columnas']}</span></div><div class="cota alto" aria-hidden="true"><span>{cifras['filas']} {t['filas']}</span></div>
<figcaption><span>{f(t['pie'])} <a href="vivo/index.html">{t['suena_link']}</a></span><span><input type="checkbox" id="pausa"><label for="pausa">{t['pausa']}</label></span></figcaption></figure>
</div>
<div class="pads w" aria-hidden="true"></div>

<section id="obra" class="w">
<div class="cab"><h2>{t['obra_h']}</h2><p>{t['obra_p']}</p></div>
<ol class="obras">{obras}</ol>
</section>

{seccion("caso", nombres[0], t['caso_h'], t['caso_p'], f"""<div class="apuesta">{opciones}
<div class="rta"><p>{replicas} {f(t['respuesta'])}</p>
{marco(t['barras_t'], f'<ul class="barras">{barras}</ul>')}
<p class="nota"><strong>{t['limite_t']}</strong>{f(t['limite_p'])}</p></div></div>
<ul class="dec">{decisiones}</ul>""", "caso_ficha", "blob/main/sitio/capas.py")}

{seccion("vivo", nombres[1], t['vivo_h'], t['vivo_p'], f"""{marco(t['vivo_t'], f'<pre class="notas" aria-hidden="true">{chip["partitura"]}</pre><p>{t["vivo_pie"]}</p>')}
<p class="mas"><a class="boton" href="vivo/index.html">{t['vivo_boton']}</a></p>""", "vivo_ficha", "blob/main/sitio/suena.js")}

{seccion("tuyo", nombres[2], t['manchas_h'], t['tuyo_p'], f"""{manchas.retazos()}
<p class="mas"><a class="boton" href="manchas/index.html">{t['tuyo_boton']}</a></p>""", "tuyo_ficha", "blob/main/sitio/manchas.js")}

{seccion("silicio", nombres[3], t['silicio_h'], t['silicio_p'], '<div class="m chips"><i></i>' + chip_("sumador", *t['chips'][0], f"""<div class="suma banco"><div class="llaves">{chip['entradas']}<p class="res">{chip['cuenta']} = <span class="total"></span></p><p>{f(t['suma_p'])}</p></div>{chip['suma']}</div>""", " open")
+ chip_("cuatro", *t['chips'][1], f"""<div class="cuatro banco"><div class="llaves">{chip['entradas_q']}<p class="res">{chip['cuenta_q']} = <span class="total"></span></p><p>{f(t['cuatro_p'])}</p></div>{chip['cuatro']}</div>""")
+ chip_(f"frase-{lang}", *t['chips'][2], f"""<div class="dice"><p class="frase" role="img" aria-label="{t['frase_t']}">{chip['lugares']}</p>
<div class="par2">{chip['frase']}<p>{f(t['frase_p'])}</p></div></div>""")
+ chip_("cifra", *t['chips'][3], f"""<div class="caja" id="cifra"><h3>{t['cifra_h']}</h3><p>{t['cifra_p']}</p><div class="cols">{vivo.columnas(t['cifra_letra'])}</div>
<div class="claves">{claves}</div>
<div class="par2"><div><p>{t['cifra_uso']}</p><p>{t['cifra_limite']}</p></div><pre class="plano" aria-hidden="true" style="--c:20">{CIFRA}</pre></div></div>""")
+ '<i></i></div>', "silicio_ficha", "tree/main/silicio")}

{seccion("ataque", nombres[4], t['ataque_h'], t['ataque_p'], f"""<div class="dos">
{marco('sitio.zarpa', codigo)}
{marco(t['medida_t'], f"{lista((a, f(b)) for a, b in t['medida'])}<p>{t['medida_p']}</p>")}
</div>""", "ataque_ficha", "blob/main/sitio/zarpa.py")}

{seccion("juego", nombres[5], t['juego_h'], t['juego_p'], f'<pre class="pista" aria-hidden="true">{PISTA}</pre>', "juego_ficha")}

{seccion("metodo", nombres[6], t['metodo_h'], t['metodo_p'], f'<ol class="pasos">{pasos}</ol>')}

{seccion("preguntas", nombres[7], t['preguntas_h'], t['preguntas_p'], f'<ul class="ayuda">{preguntas}</ul>')}

{seccion("contacto", nombres[8], t['contacto_h'], t['contacto_p'], f"""<p><a class="correo" href="{correo}">{CORREO}</a></p>
<p class="redes"><a rel="me" href="{GITHUB}">GitHub</a><a rel="me" href="{X}">X</a></p>
{arte('sello', sello[1], capas.sello.COLS, t['sello'])}""", "datos")}
</main>
<div class="pads w" aria-hidden="true"></div>
<footer class="w">azoth gemini orpimentum rubedo antimonium<p><a href="{REPO}tree/main/sitio">{t['licencia']}</a><a href="1k/index.html">{t['kilo_link']}</a></p></footer>
</body>
</html>
""")


def perdida(textos):
    """La pagina de error. Hay una sola para todo el sitio, asi que habla en los dos idiomas y sus enlaces son completos."""
    bloques = "".join(f'<div lang="{lang}"><h1>{t["perdido_h"]}</h1><p>{t["perdido_p"]}</p><p><a href="{SITIO}{"" if lang == "es" else lang + "/"}">{t["perdido_a"]}</a></p></div>'
                      for lang, t in textos.items())
    return ascii_puro(f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>404. Agust\u00edn Lanza</title>
<meta name="robots" content="noindex">
<link rel="icon" href="{FAVICON}">
<style>:root{{color-scheme:dark}}body{{margin:0;min-height:100vh;display:grid;align-content:center;gap:3rem;padding:2rem max(2rem,12vw);background:#0b0906;color:#efe6d6;font:1rem/1.65 ui-monospace,Consolas,'DejaVu Sans Mono',Menlo,monospace}}
h1{{margin:0;font-size:clamp(1.8rem,5vw,3.4rem);line-height:1.1;letter-spacing:-.045em;color:#fff9ee}}p{{margin:.8rem 0 0}}a{{color:#f5a524;text-underline-offset:.3em}}</style>
</head>
<body>
{bloques}
</body>
</html>
""").encode("ascii")


def armar(veneno=False):
    """Compila el programa. Devuelve las paginas como {ruta: bytes} y las cifras medidas."""
    fuente = (RAIZ / "sitio.zarpa").read_bytes().decode("utf-8").replace("\r\n", "\n")
    textos, afirmaciones, ataques = zarpa.leer(fuente)
    *leo, visibles = capas.leopardo_partes()
    sello = capas.sello_partes()
    svg = leopardo.standalone()
    peso = "".join(leo).encode()
    base = dict(chars=visibles, svg_b=len(svg.encode()), leo_b=len(peso), veces=GIF // len(peso),
                leo=kb(peso), gif=round(GIF / 1000), svg_gz=kb(comprimir(svg)), leo_gz=kb(comprimir("".join(leo))),
                ataques=len(ataques), columnas=capas.COLUMNAS, filas=leopardo.FG.shape[0])
    if base["leo"] >= 50:
        raise zarpa.Error(0, "la apuesta dice que el leopardo pesa menos de 50 KB")
    paginas, medidas, breves = {}, {}, {}
    for lang, t in textos.items():
        ruta = "index.html" if lang == "es" else f"{lang}/index.html"
        chip = chips(lang)
        cifras = dict(base, **chip["cifras"], peso=0, peso_gz=0)
        while True:  # la pagina contiene su propio peso: se repite hasta que coincide
            texto = pagina(lang, zarpa.envenenar(t) if veneno else t, leo, sello, cifras, muestra(fuente), chip)
            medido = dict(cifras, peso=kb(texto.encode()), peso_gz=kb(comprimir(texto)))
            if medido == cifras:
                break
            cifras = medido
        paginas[ruta], medidas[ruta] = texto.encode("ascii"), cifras
        breve = ascii_puro(kilo.pagina(lang, t, CORREO)).encode("ascii")
        if len(breve) > kilo.LIMITE:
            raise zarpa.Error(0, f"la version de 1 KB en {lang} pesa {len(breve)} bytes")
        breves[ruta.replace("index.html", "1k/index.html")] = breve
        sonora = ascii_puro(suena.pagina(lang, t, SITIO))
        if motivo := suena.revisar(sonora):
            raise zarpa.Error(0, f"la pagina que suena en {lang} {motivo}")
        breves[ruta.replace("index.html", "vivo/index.html")] = sonora.encode("ascii")
        propia = ascii_puro(manchas.pagina(lang, t, SITIO))
        if motivo := manchas.revisar(propia):
            raise zarpa.Error(0, f"la pagina de las manchas en {lang} {motivo}")
        breves[ruta.replace("index.html", "manchas/index.html")] = propia.encode("ascii")
    if veneno:
        for ruta, datos in paginas.items():
            if "sola" in zarpa.rotas(afirmaciones, datos):
                raise zarpa.Error(0, f"un texto hostil llega como HTML a {ruta}")
    else:
        zarpa.atacar(afirmaciones, ataques, paginas)
    breves["404.html"] = perdida(textos)
    return paginas | breves, medidas


def main():
    try:
        paginas, medidas = armar()
        armar(veneno=True)
    except zarpa.Error as e:
        sys.exit(f"No compila. {e}")
    if "--comprobar" in sys.argv[1:]:
        distintas = [r for r, b in paginas.items() if not (DESTINO / r).exists() or (DESTINO / r).read_bytes() != b]
        if distintas:
            sys.exit(f"docs/ no coincide con el codigo: {', '.join(distintas)}. Corre python construir.py")
        print("docs/ es identico, byte por byte, a lo que arma el codigo.")
        return
    for ruta, datos in paginas.items():
        (DESTINO / ruta).parent.mkdir(parents=True, exist_ok=True)
        (DESTINO / ruta).write_bytes(datos)
        print(ruta, len(datos), "bytes", medidas.get(ruta, ""))
    (DESTINO / ".nojekyll").touch()


if __name__ == "__main__":
    main()
