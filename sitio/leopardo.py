"""El leopardo de ascii-hero.gif como texto SVG, con animación suave y liviana.

Cada celda de la grilla de 120x60 es un carácter real. La respiración es un
fundido entre dos estados del retrato (tenue y brillante) que baja por franjas,
así que hacen falta pocas animaciones y casi no hay texto repetido. El fundido
avanza en 26 pasos: se ve continuo y el navegador redibuja mucho menos.
"""
import base64
import html
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

COLS, ROWS, CW, CH = 120, 60, 5, 7
RAMP = " .:-=+*#%@"
LEVELS = 9
BAND = 4        # filas por franja
BREATH = 2.6    # segundos de ida; la vuelta dura lo mismo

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


def chars(cells):
    """Un <text> por nivel de brillo; cada carácter lleva su x y su y."""
    levels = defaultdict(list)
    for y, x, g, lv in cells:
        if g:
            levels[lv].append((y, x, g))
    return "".join(
        '<text class="l{}" x="{}" y="{}">{}</text>'.format(
            lv, " ".join(str(x * CW) for _, x, _ in c), " ".join(str(y * CH + 6) for y, _, _ in c),
            html.escape("".join(RAMP[g] for _, _, g in c)))
        for lv, c in sorted(levels.items(), key=lambda item: str(item[0])))


def body():
    (g0, l0), (g1, l1) = state(0.88), state(1.10)
    still, eyes, low, high = [], [], defaultdict(list), defaultdict(list)
    for y, x in np.argwhere(FG):
        dim, lit = (y, x, g0[y, x], l0[y, x]), (y, x, g1[y, x], l1[y, x])
        if EYES[y, x]:
            eyes.append((y, x, g1[y, x], "e" if IRIS[y, x] else l1[y, x]))
        elif dim == lit:
            still.append(dim)
        else:
            low[y // BAND].append(dim)
            high[y // BAND].append(lit)
    out = ['<g class="leo" font-size="8">', chars(still)]
    for band in sorted(low):
        delay = f'style="animation-delay:{band * 0.17 - 2 * BREATH:.2f}s"'
        out.append(f'<g class="lo" {delay}>{chars(low[band])}</g><g class="hi" {delay}>{chars(high[band])}</g>')
    out.append(f'<g class="blink">{chars(eyes)}</g></g>')
    return "\n".join(out)


def css():
    rules = []
    for i in range(LEVELS):
        v = min(255, 310 * (i / (LEVELS - 1)) ** 1.3)
        bold = ";font-weight:700" if i >= 5 else ""
        rules.append(f".l{i}{{fill:rgb({v * .95:.0f},{v * .99:.0f},{v:.0f}){bold}}}")
    return "".join(rules) + (
        ".le{fill:#4ade80;font-weight:700}.crt{fill:#000}"
        ".leo{font-family:Consolas,'DejaVu Sans Mono',Menlo,'Liberation Mono',monospace}"
        "@keyframes fade{from{opacity:0}to{opacity:1}}"
        f".hi{{opacity:0;animation:fade {BREATH}s steps(26) infinite alternate}}"
        f".lo{{animation:fade {BREATH}s steps(26) infinite alternate-reverse}}"
        "@keyframes blink{0%,93%,100%{opacity:1}95.5%,96.5%{opacity:.08}}"
        ".blink{animation:blink 6.5s ease-in-out infinite}")


def standalone():
    w, h = COLS * CW, ROWS * CH
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="Leopardo de las nieves en ASCII"><style>{css()}{REDUCED}</style>'
            f'<rect width="{w}" height="{h}" class="crt"/>{body()}</svg>')


REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
