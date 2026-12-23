"""El leopardo de ascii-hero.gif como texto SVG: un byte por carácter.

La grilla de 120x60 se escribe como texto corrido, sin guardar colores ni una
posición por letra. La luz sale del propio ASCII: un filtro mide lo tupidos que
están los caracteres alrededor de cada uno y con eso decide su brillo.
"""
import base64
import html
import zlib
from pathlib import Path

import numpy as np

COLS, ROWS, CW, CH = 120, 60, 5, 7
RAMP = " .:-=+*#%@"
LEVELS = 9
BREATH = 2.6    # segundos que tarda la sombra en cruzar medio retrato

gx, gy = np.meshgrid(np.arange(COLS, dtype=float), np.arange(ROWS, dtype=float))
_raw = zlib.decompress(base64.b85decode((Path(__file__).parent / "retrato.b85").read_text().strip()))
BASE = np.frombuffer(_raw, np.uint8).reshape(ROWS, COLS) / 63.0
FG = BASE > 0.015
LIFTED = np.where(FG, BASE ** 0.86, 0)
DITHER = np.random.default_rng(116).random((ROWS, COLS)).astype(np.float32)


def eye(cx, sx, sy):
    return np.exp(-(((gx - cx) / sx) ** 2 + ((gy - 24.5) / sy) ** 2))


EYES = eye(48.8, 3.0, 1.35) + eye(70.6, 3.0, 1.35) > 0.35
IRIS = eye(49.0, 1.55, 0.85) + eye(70.4, 1.55, 0.85) > 0.62


def state(gain):
    lum = np.clip(LIFTED * gain, 0, 1)
    lum = np.where(IRIS, np.maximum(lum, 0.7), lum)
    glyph = np.rint(np.clip(lum + (DITHER - 0.5) * 0.075, 0, 1) * (len(RAMP) - 1)).astype(int)
    level = np.rint((0.24 + 0.76 * lum) * (LEVELS - 1)).astype(int)
    return np.where(FG, glyph, 0), level


# Cuánta luz recibe un carácter según lo tupidos que están sus vecinos. Ajustada contra
# el retrato de nueve capas de brillo: a escala de un carácter coinciden en r = 0,99.
CURVA = ".19 .25 .58 .77 .93 .97 .97 .97 .97 .97 .97"
LUZ = ('<filter id="z"><feGaussianBlur in="SourceAlpha" stdDeviation="2.2"/><feComponentTransfer>'
       f'<feFuncA type="table" tableValues="{CURVA}"/></feComponentTransfer><feComposite in="SourceGraphic" operator="in"/></filter>')


def renglones(filas, cw=CW, ch=CH, base=6):
    """Texto corrido: un byte por carácter y una sola posición por renglón."""
    out = []
    for y, fila in enumerate(filas):
        t = fila.strip()
        if t:
            x, largo = (len(fila) - len(fila.lstrip())) * cw, f' textLength="{len(t) * cw:g}"' if len(t) > 1 else ""
            out.append(f'<text x="{x:g}" y="{y * ch + base:g}"{largo}>{html.escape(t, quote=False)}</text>')
    return "".join(out)


def dibujar(glyph, mask):
    return renglones("".join(RAMP[g] if m else " " for g, m in zip(*fila)) for fila in zip(glyph, mask))


def body(fondo="#000"):
    glyph, _ = state(1.10)
    return (f'<defs>{LUZ}<linearGradient id="o" x2="0" y2="1"><stop stop-color="{fondo}" stop-opacity="0"/><stop offset=".5" stop-color="{fondo}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{fondo}" stop-opacity="0"/></linearGradient></defs><g class="leo">'
            f'<g filter="url(#z)">{dibujar(glyph, ~EYES)}</g><rect class="ola" y="-240" width="{COLS * CW}" height="240" fill="url(#o)"/>'
            f'<g class="blink"><g filter="url(#z)">{dibujar(glyph, EYES & ~IRIS)}</g><g class="le">{dibujar(glyph, IRIS)}</g></g></g>')


LETRA = ("text{white-space:pre}.leo{font:700 8px Consolas,'DejaVu Sans Mono',Menlo,'Liberation Mono',monospace}")


def css():
    return LETRA + (
        ".leo{fill:#f0faff}.le{fill:#4ade80}"
        # Una sombra baja por el retrato: una sola pieza en movimiento para todo el pelaje.
        f"@keyframes ola{{0%{{opacity:1}}to{{opacity:1;transform:translateY({ROWS * CH + 240}px)}}}}"
        f".ola{{opacity:0;animation:ola {2 * BREATH}s steps(52) 5}}"
        "@keyframes blink{0%,93%,100%{opacity:1}95.5%,96.5%{opacity:.08}}"
        ".blink{animation:blink 6.5s steps(5) 4}")


def standalone():
    w, h = COLS * CW, ROWS * CH
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="Leopardo de las nieves en ASCII"><style>{css()}{REDUCED}</style>'
            f'<rect width="{w}" height="{h}"/>{body()}</svg>')


REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
