"""El leopardo que suena, sin JavaScript: solo HTML y CSS, en un archivo de letras ASCII.

El sonido va escrito en el codigo como texto (base64), y ese texto esta acomodado para dibujar al
leopardo: el navegador ignora los espacios, la persona que abre el codigo ve el retrato.
El dibujo sigue a la musica porque CSS sabe si un audio esta sonando (:playing) y todos los
movimientos duran lo mismo que la cancion. Los tiempos salen de medir el sonido de verdad.
"""
import json
import re
from pathlib import Path

import numpy as np

import capas
import chip
import leopardo
import pelaje
import tocar

RAIZ = Path(__file__).parent
LIMITE = 160_000
CODIGO = "https://github.com/Lanza17/Lanza17/blob/main/sitio/docs/"
CELDAS_X, CELDAS_Y = 12, 7
# Lo que tarda cada vuelta de la cancion, medido: Chrome hace una pausa cortita al volver a empezar.
DURA, DURA_FIREFOX = 17.37, 17.29
NOMBRES = ["la", "do", "re", "mi", "sol", "la"]
CORTE = np.s_[:, capas.IZQUIERDA:capas.IZQUIERDA + capas.COLUMNAS]


def guardado():
    """El sonido guardado, si todavia es el que calcula el circuito."""
    d = json.loads(tocar.DATOS.read_text("ascii"))
    if d["pasos"] != [list(map(int, p)) for p in tocar.melodia()]:
        raise ValueError("suena.json no coincide con contador.zarpa. Corre python tocar.py")
    return d


def retrato_de(letras, lleno=.48):
    """Acomoda las letras, en orden, sobre las partes claras del retrato. Entran todas y ninguna sobra."""
    alto = int(np.ceil((len(letras) / lleno / 1.88) ** .5))
    ancho = int(np.ceil(alto * 1.88))
    luz = np.where(leopardo.FG, leopardo.LIFTED, -1)[CORTE]
    luz = np.where(leopardo.IRIS[CORTE], -1, luz)
    y = (np.arange(alto) + .5) / alto * luz.shape[0] - .5
    x = (np.arange(ancho) + .5) / ancho * luz.shape[1] - .5
    j, i = np.clip(y.astype(int), 0, luz.shape[0] - 2), np.clip(x.astype(int), 0, luz.shape[1] - 2)
    a, b = np.clip(x - i, 0, 1), np.clip(y - j, 0, 1)[:, None]
    fino = (luz[j][:, i] * (1 - a) + luz[j][:, i + 1] * a) * (1 - b) + (luz[j + 1][:, i] * (1 - a) + luz[j + 1][:, i + 1] * a) * b
    # Trama ordenada: reparte los huecos en lugar de cortar de golpe entre claro y oscuro.
    trama = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
    puntaje = np.round(fino + .3 * np.tile(trama, (alto // 4 + 1, ancho // 4 + 1))[:alto, :ancho], 6)
    elegidas = np.zeros(alto * ancho, bool)
    elegidas[np.argsort(-puntaje.ravel(), kind="stable")[:len(letras)]] = True
    una = iter(letras)
    filas = ["".join(next(una) if e else " " for e in fila).rstrip() for fila in elegidas.reshape(alto, ancho)]
    return "\n".join(f for f in filas if f)


def cadena(filas):
    return '"' + "\\A ".join(filas) + '"'


def anillo(ancho=33, alto=23):
    """Una ola vista desde arriba: dos aros hechos con piezas del chip."""
    trama = chip.mosaico()
    y, x = np.mgrid[0:alto, 0:ancho]
    r = np.hypot((x - ancho // 2) / (ancho / 2), (y - alto // 2) / (alto / 2))
    dentro = (np.abs(r - .9) < .085) | (np.abs(r - .52) < .06)
    return ["".join((trama[j + 6][i + 20] if trama[j + 6][i + 20] != " " else ":") if dentro[j, i] else " "
                    for i in range(ancho)).rstrip() for j in range(alto)]


def pct(t):
    return f"{t / tocar.PASOS * 100:.2f}".rstrip("0").rstrip(".") + "%"


def css_pozos(pasos):
    """Cada nota tiene su lugar en la pantalla. Cuando suena, sale una ola de ahi."""
    out, largo = [], 1.1 / tocar.PASO
    for k in range(6):
        golpes = [i for i, (_, unos, suena, _) in enumerate(pasos) if suena and unos == k]
        cuadros = ["0%{transform:scale(.1);opacity:0}"] if 0 not in golpes else []
        for g, sigue in zip(golpes, golpes[1:] + [tocar.PASOS]):
            cuadros.append(pct(g) + "{transform:scale(.1);opacity:.9}")
            fin = min(largo, sigue - g - .02)
            avance = fin / largo
            cuadros.append(pct(g + fin) + f"{{transform:scale({.1 + .9 * avance:.2f});opacity:{.9 * (1 - avance):.2f}}}")
            if sigue - g - .02 > largo:
                cuadros.append(pct(sigue - .02) + "{transform:scale(.1);opacity:0}")
        out.append(f"@keyframes pozo{k}{{{''.join(cuadros)}}}.p{k}::before{{animation-name:pozo{k}}}")
    return "".join(out)


def css_espectro(filas):
    """Las barras copian el espectro medido en la cancion, paso por paso."""
    out = []
    for b, fila in enumerate(filas):
        v = [round((1 - int(c) / 9) * 100) for c in fila]
        cuadros = []
        for i, x in enumerate(v + v[:1]):
            if 0 < i < len(v) and v[i - 1] == x == (v + v[:1])[i + 1]:
                continue
            cuadros.append(f"{pct(i)}{{transform:translateY({x}%)}}")
        out.append(f"@keyframes b{b}{{{''.join(cuadros)}}}.barras i:nth-child({b + 1}) b{{animation-name:b{b}}}")
    return "".join(out)


def css_mouse():
    """La grilla sabe donde esta el mouse. La cabeza y los ojos giran hacia ahi."""
    x = "".join(f".escena:has(b:nth-child({i + 1}):hover){{--mx:{max(-1, min(1, ((i + .5) / CELDAS_X - .7) * 1.7)):.2f}}}" for i in range(CELDAS_X))
    y = "".join(f".escena:has(u:nth-child({i + 1}):hover){{--my:{max(-1, min(1, ((i + .5) / CELDAS_Y - .45) * 2)):.2f}}}" for i in range(CELDAS_Y))
    return x + y


def css_teclas():
    return "".join(f".escena:has(~main #n{k}:playing) .p{k}::after{{animation:toca 1s ease-out}}" for k in range(6))


def tecla(id_, nombre, texto, letras, extra=""):
    return (f'<span class="tecla"><audio id="{id_}" controls {extra}aria-label="{nombre}" src="data:audio/webm;base64,\n{retrato_de(letras)}\n">'
            f'</audio><b aria-hidden="true">{texto}</b></span>')


def pagina(lang, t, sitio):
    es = lang == "es"
    d = guardado()
    cuerpo, ojos, _ = capas.leopardo_partes()
    texto = re.sub(r"\n\s*", "", re.sub(r"/\*.*?\*/", "", (RAIZ / "suena.css").read_text("ascii"), flags=re.S))
    datos = f":root{{--t:{cuerpo};--piel:{pelaje.css()};--anillo:{cadena(anillo())};--dura:{DURA}s}}@supports (-moz-appearance:none){{:root{{--dura:{DURA_FIREFOX}s}}}}"
    estilo = texto + datos + css_mouse() + css_teclas() + css_pozos(d["pasos"]) + css_espectro(d["espectro"])
    trama = [(f * 2)[:tocar.BARRAS * 10] for f in chip.mosaico(t["oculto"])[:18]]
    barras = "".join("<i><b>" + "\n".join(f[b * 10:b * 10 + 10] for f in trama) + "</b></i>" for b in range(tocar.BARRAS))
    tira = "\n".join(f"{n:05b} &gt; [chip] &gt; {unos}  {NOMBRES[unos] if suena else ''}" for n, unos, suena, _ in d["pasos"])
    teclas = "".join(tecla(f"n{k}", f"{t['suena_nota']} {n}", n, x) for k, (n, x) in enumerate(zip(NOMBRES, d["teclas"])))
    celdas = ("<u>" + "<b></b>" * CELDAS_X + "</u>") * CELDAS_Y
    propia, otra = ("vivo/", "en/vivo/") if es else ("en/vivo/", "vivo/")
    otro = "en" if es else "es"
    html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; media-src data:; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['suena_titulo']}</title>
<meta name="description" content="{t['suena_descripcion']}">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#0b0906">
<link rel="canonical" href="{sitio}{propia}">
<link rel="alternate" hreflang="{lang}" href="{sitio}{propia}">
<link rel="alternate" hreflang="{otro}" href="{sitio}{otra}">
<meta property="og:title" content="{t['suena_titulo']}">
<meta property="og:description" content="{t['suena_descripcion']}">
<meta property="og:image" content="{sitio}tarjeta-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<style>{estilo}</style>
</head>
<body>
<div class="escena" aria-hidden="true">
<div class="piel"><p><i></i><i></i><i></i></p><p><i></i><i></i><i></i></p></div>
<div class="celdas">{celdas}</div>
<div class="musica"><div class="barras">{barras}</div>{''.join(f'<span class="p{k}"></span>' for k in range(6))}</div>
<div class="gira"><pre class="leo">{ojos}</pre></div>
</div>
<header><a href="../index.html">LANZA17</a><a href="{'../en/vivo/index.html' if es else '../../vivo/index.html'}" hreflang="{otro}" lang="{otro}">{t['otro']}</a></header>
<main>
<h1>{t['suena_h']}</h1>
<p class="ayuda">{t['suena_p']}</p>
<p class="ayuda">{t['suena_letras']} <a href="{CODIGO}{propia}index.html#L@LINEA@">{t['suena_ver']}</a></p>
<p class="vieja">{t['suena_viejo']}</p>
<div class="teclado">
<!-- {t['suena_codigo']} -->
{tecla("cancion", t['suena_cancion'], t['suena_cancion'], d["cancion"], "loop ")}
<div class="notas">{teclas}</div></div>
<div class="tira" aria-hidden="true"><pre>{tira}</pre></div>
</main>
</body>
</html>
"""
    return html.replace("@LINEA@", str(html[:html.index('id="cancion"')].count("\n") + 1))


def revisar(texto):
    """Las promesas de esta pagina. Devuelve el motivo si alguna no se cumple."""
    if len(texto) > LIMITE:
        return f"pesa {len(texto)} bytes y el tope es {LIMITE}"
    if re.search(r"<script|<svg|<img|<iframe|javascript:|\son\w+\s*=", texto, re.I):
        return "tiene algo que se puede ejecutar o traer de afuera"
    if re.search(r'src="(?!data:audio/webm;base64,)', texto):
        return "trae un archivo de otro lado"
    if "default-src 'none'" not in texto or re.search(r"(script|connect)-src", texto):
        return "deja correr programas o conectarse"
    if not texto.isascii():
        return "tiene letras que no son ASCII"
    d = guardado()
    for letras in (d["cancion"], *d["teclas"]):
        if letras not in re.sub(r"\s", "", texto):
            return "perdio letras del sonido al dibujar el retrato"
    return None
