"""Tu leopardo: de un nombre salen unas manchas y una melodia, siempre las mismas.

Usa JavaScript porque el nombre se escribe en la pagina. Va en un solo archivo, sin bibliotecas,
y la politica de seguridad solo deja correr ese texto exacto. No se conecta a ningun lado.
"""
import html
import json
import re
import subprocess
from pathlib import Path

import numpy as np

import capas
import leopardo
import suena
import vivo

RAIZ = Path(__file__).parent
LIMITE = 34_000
CURVA = ".19 .25 .58 .77 .93 .97 .97 .97 .97 .97 .97"  # la misma luz que scripts/leopardo.py


def difuminar(a, s=3.2):
    r = int(3 * s)
    k = np.exp(-(np.arange(-r, r + 1) / s) ** 2 / 2)
    for eje in (0, 1):
        a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k / k.sum(), "valid"), eje, a)
    return a


def letras(a):
    return "".join(chr(35 + int(v)) for v in np.rint(np.clip(a, 0, 1) * 63).ravel())


def datos(textos):
    corte = np.s_[:, capas.IZQUIERDA:capas.IZQUIERDA + capas.COLUMNAS]
    luz, fondo, iris = np.clip(leopardo.LIFTED[corte] * 1.1, 0, 1), leopardo.FG[corte], leopardo.IRIS[corte]
    # El lomo es el retrato sin sus manchas: queda la luz y se borra el dibujo.
    lomo = np.where(fondo, difuminar(np.where(fondo, luz, 0)) / np.maximum(difuminar(fondo.astype(float)), 1e-3), 0)
    y, x = np.mgrid[:luz.shape[0], :luz.shape[1]]
    zona = (((x - 41) / 21) ** 2 + ((y - 29) / 13) ** 2 - .75) / .5  # 0 en la cara, 1 en el cuerpo
    circuito, _, _ = vivo.abrir("contador")
    n = dict(circuito.salidas)
    return dict(cara=letras(np.where(fondo, np.maximum(luz, 1 / 63), 0)), lomo=letras(lomo), zona=letras(zona),
                ancho=luz.shape[1], alto=luz.shape[0], iris=[[int(b), int(a)] for a, b in np.argwhere(iris)],
                piezas=[list(p) for p in circuito.piezas], salidas=[n["n0"], n["n1"], n["n2"]], notas=suena.NOTAS, textos=textos)


def programa(textos):
    texto = re.sub(r"^\s*//.*\n", "", (RAIZ / "manchas.js").read_text("ascii"), flags=re.M)
    texto = re.sub(r"\n\s*", "\n", texto).strip()
    return texto.replace("DATOS", json.dumps(datos(textos), separators=(",", ":")).replace("<", "\\u003c"), 1)


NOMBRES = ("Lanza17", "octocat", "hubot")  # los ejemplos de la portada
RETAZO = """;console.log(NOMBRES.map(n => { const m = manchas(n, 440, 214.5); return n + "\\n" + Array.from({length: 14}, (_, y) => Array.from({length: 38},
(_, x) => RAMPA[Math.round(Math.max(.08, Math.min(1, .16 + .84 * m(x * 4, y * 6.5) + grano(~(y * 110 + x)) * .16)) * 9)]).join("")).join("\\n"); }).join("\\n"));"""


def calcular():
    """Los retazos de la portada, con el mismo programa que corre en la pagina. Necesita Node."""
    js = programa({})
    js = js[:js.index("const $ =")] + RETAZO.replace("NOMBRES", json.dumps(NOMBRES))
    return subprocess.run(["node", "-"], input=js, capture_output=True, text=True, check=True).stdout


def retazos():
    """El pelaje de cada ejemplo, ya calculado en manchas.txt: la portada no usa JavaScript."""
    f = (RAIZ / "manchas.txt").read_text("ascii").splitlines()
    return '<div class="retazos">' + "".join(
        f'<figure><pre aria-hidden="true">{html.escape(chr(10).join(f[i + 1:i + 15]), quote=False)}</pre><figcaption>{f[i]}</figcaption></figure>'
        for i in range(0, len(f), 15)) + "</div>"


def pagina(lang, t, sitio):
    es = lang == "es"
    propia, otra = ("manchas/", "en/manchas/") if es else ("en/manchas/", "manchas/")
    cruce = "../en/manchas/index.html" if es else "../../manchas/index.html"
    estilo = re.sub(r"\n\s*", "", (RAIZ / "manchas.css").read_text("ascii"))
    claro = {k: html.unescape(t[f"manchas_{k}"]) for k in ("alt", "ficha", "parar", "copiado")}
    js = programa(dict(claro, curva=CURVA, direccion=sitio + propia, pie=(sitio + propia).removeprefix("https://").rstrip("/")))
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {suena.huella(js)}; style-src {suena.huella(estilo)}; img-src data:; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['manchas_titulo']}</title>
<meta name="description" content="{t['manchas_descripcion']}">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#0b0906">
<link rel="canonical" href="{sitio}{propia}">
<link rel="alternate" hreflang="{lang}" href="{sitio}{propia}">
<link rel="alternate" hreflang="{'en' if es else 'es'}" href="{sitio}{otra}">
<meta property="og:title" content="{t['manchas_titulo']}">
<meta property="og:description" content="{t['manchas_descripcion']}">
<meta property="og:image" content="{sitio}tarjeta-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<style>{estilo}</style>
</head>
<body>
<header><a href="../index.html">LANZA17</a><a href="{cruce}" hreflang="{'en' if es else 'es'}" lang="{'en' if es else 'es'}">{t['otro']}</a></header>
<main>
<h1>{t['manchas_h']}</h1>
<p class="ayuda">{t['manchas_p']}</p>
<noscript><p>{t['manchas_sin']}</p></noscript>
<div class="taller">
<label for="nombre">{t['manchas_campo']}</label>
<input id="nombre" maxlength="40" placeholder="Lanza17" autocomplete="off" autocapitalize="off" spellcheck="false">
<img class="foto" alt="">
<p class="controles"><button type="button" id="sonar">{t['manchas_sonar']}</button><a id="bajar">{t['manchas_bajar']}</a><button type="button" id="copiar">{t['manchas_copiar']}</button></p>
<p class="linea"></p>
<p class="nota">{t['manchas_uso']}</p>
<pre class="cuenta" aria-hidden="true"></pre>
</div>
</main>
<script>{js}</script>
</body>
</html>
"""


def revisar(texto):
    """Las mismas promesas que la pagina que suena, con su propio tope."""
    if len(texto) > LIMITE:
        return f"pesa {len(texto)} bytes y el tope es {LIMITE}"
    return suena.revisar(texto)


if __name__ == "__main__":
    (RAIZ / "manchas.txt").write_bytes(calcular().encode("ascii"))
