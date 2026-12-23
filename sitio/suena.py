"""La única página con JavaScript: el leopardo que suena y responde al mouse.

Se arma en un solo archivo, sin bibliotecas ni nada que bajar. El programa va adentro y la
política de seguridad solo deja correr ese texto exacto: lleva su huella SHA-256. Tampoco la
deja conectarse a ningún lado. El sonido lo inventa la página, sin pedir permisos. Escuchar el
micrófono o la compu es opcional: se pide al tocar un botón, no se graba y no sale de ahí.
"""
import base64
import hashlib
import json
import re
from pathlib import Path

import numpy as np

import capas
import chip
import leopardo
import pelaje
import vivo

RAIZ = Path(__file__).parent
LIMITE = 42_000
NOTAS = [0, 3, 5, 7, 10, 12]  # pentatónica menor: una nota por cada cantidad de unos, de 0 a 5
PROHIBIDO = ("MediaRecorder", "RTCPeerConnection", "sendBeacon", "drawImage", "fetch(", "XMLHttpRequest", "WebSocket", "eval(", "innerHTML", "infinite")


def datos(oculto):
    corte = np.s_[:, capas.IZQUIERDA:capas.IZQUIERDA + capas.COLUMNAS]
    luz, fondo, iris = (m[corte] for m in (leopardo.BASE, leopardo.FG, leopardo.IRIS))
    valores = np.rint(np.where(fondo, luz, 0) * 63).astype(int) + 35
    circuito, _, _ = vivo.abrir("contador")
    n = {nombre: cable for nombre, cable in circuito.salidas}
    # Un punto por ojo: el centro de cada mancha verde.
    y, x = np.nonzero(iris)
    ojos = [[int(np.rint(x[lado].mean())), int(np.rint(y[lado].mean()))] for lado in (x < 48, x >= 48)]
    return dict(luz="".join(chr(c) for c in valores.ravel()), ancho=luz.shape[1], alto=luz.shape[0], ojos=ojos,
                piel=pelaje.mosaico(), chip=chip.mosaico(oculto), notas=NOTAS,
                piezas=[list(p) for p in circuito.piezas], salidas=[n["n0"], n["n1"], n["n2"]])


def programa(oculto):
    texto = re.sub(r"^\s*//.*\n", "", (RAIZ / "suena.js").read_text("ascii"), flags=re.M)
    texto = re.sub(r"\n\s*", "\n", texto).strip()
    # "<" se escapa para que ningún dato pueda cerrar la etiqueta <script>.
    return texto.replace("DATOS", json.dumps(datos(oculto), separators=(",", ":")).replace("<", "\\u003c"), 1)


def huella(texto):
    return "'sha256-" + base64.b64encode(hashlib.sha256(texto.encode()).digest()).decode() + "'"


def pagina(lang, t, sitio):
    es = lang == "es"
    estilo = re.sub(r"\n\s*", "", re.sub(r"/\*.*?\*/", "", (RAIZ / "suena.css").read_text("ascii"), flags=re.S))
    js = programa(t["oculto"])
    corte = np.s_[:, capas.IZQUIERDA:capas.IZQUIERDA + capas.COLUMNAS]
    fijo = "\n".join(capas.texto(leopardo.state(1.1)[0][corte], leopardo.FG[corte]))
    propia, otra = ("vivo/", "en/vivo/") if es else ("en/vivo/", "vivo/")
    vuelta = "../index.html"
    cruce = "../en/vivo/index.html" if es else "../../vivo/index.html"
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src {huella(js)}; style-src {huella(estilo)}; media-src blob:; img-src data:; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['suena_titulo']}</title>
<meta name="description" content="{t['suena_descripcion']}">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#0b0906">
<link rel="canonical" href="{sitio}{propia}">
<link rel="alternate" hreflang="{lang}" href="{sitio}{propia}">
<link rel="alternate" hreflang="{'en' if es else 'es'}" href="{sitio}{otra}">
<meta property="og:title" content="{t['suena_titulo']}">
<meta property="og:description" content="{t['suena_descripcion']}">
<meta property="og:image" content="{sitio}tarjeta-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<style>{estilo}</style>
</head>
<body>
<div class="escena" role="img" aria-label="{t['retrato']}"><span class="regla">0000000000</span>
<pre class="fijo">{fijo}</pre><pre class="pelo"></pre>{'<pre class="o"></pre>' * 3}{'<pre class="g"></pre>' * 5}<pre class="v"></pre></div>
<header><a href="{vuelta}">LANZA17</a><a href="{cruce}" hreflang="{'en' if es else 'es'}" lang="{'en' if es else 'es'}">{t['otro']}</a></header>
<main>
<h1>{t['suena_h']}</h1>
<p class="ayuda">{t['suena_p']}</p>
<noscript><p>{t['suena_sin']}</p></noscript>
<p class="controles"><input type="checkbox" id="mudo"><label for="mudo">{t['suena_mudo']}</label><input type="checkbox" id="quieto"><label for="quieto">{t['suena_pausa']}</label><input type="file" id="cancion" accept="audio/*"><label for="cancion" data-volver="{t['suena_volver']}" data-error="{t['suena_error']}">{t['suena_cancion']}</label><button type="button" id="mic" data-parar="{t['suena_parar']}" data-si="{t['suena_si']}" data-no="{t['suena_no']}">{t['suena_mic']}</button><button type="button" id="compu" data-mudo="{t['suena_sinsonido']}">{t['suena_compu']}</button></p>
<p class="cuenta" aria-hidden="true"></p>
</main>
<script>{js}</script>
</body>
</html>
"""


def revisar(texto):
    """Las promesas de esta página. Devuelve el motivo si alguna no se cumple."""
    if len(texto) > LIMITE:
        return f"pesa {len(texto)} bytes y el tope es {LIMITE}"
    malos = [c for c in PROHIBIDO if c in texto]
    if malos:
        return f"usa {', '.join(malos)}"
    if "connect-src" in texto or "default-src 'none'" not in texto:
        return "se puede conectar a otro lado"
    return None
