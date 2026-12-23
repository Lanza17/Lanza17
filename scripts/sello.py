"""Grabado alquímico en ASCII, con la misma rampa y la misma luz que el leopardo.

La escena se calcula como un relieve (uróboros, triángulo, sol y luna) y cada
celda se convierte en un carácter. La luz da la vuelta al anillo por sectores.
"""
import numpy as np

import leopardo

COLS, ROWS, CW, CH = 84, 60, 5, 7
SIZE = ROWS * CH
SECTORS, TURN = 20, 3.2
SS = 2  # submuestras por píxel de alto


def smooth(edge, width):
    return np.clip(0.5 - edge / width, 0, 1)


def grid():
    h, w = ROWS * SS * 2, COLS * SS * 2
    y, x = np.mgrid[0:h, 0:w]
    px = (x + 0.5) / w * COLS * CW - COLS * CW / 2
    py = SIZE / 2 - (y + 0.5) / h * SIZE
    return px / (SIZE / 2), py / (SIZE / 2)


def to_cells(field):
    n = SS * 2
    return field.reshape(ROWS, n, COLS, n).mean(axis=(1, 3))


def segment(x, y, a, b):
    ax, ay, bx, by = *a, *b
    t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
    return np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))


def serpent(x, y):
    """Anillo que se afina hasta la cola, con escamas y luz desde arriba a la izquierda."""
    r, start, radius = np.hypot(x, y), np.radians(62), 0.84
    f = ((start - np.arctan2(y, x)) % (2 * np.pi)) / (2 * np.pi)
    width = 0.028 + 0.082 * (1 - f) ** 0.6 * np.clip(f * 14 + 0.62, 0, 1)
    v = (r - radius) / width
    body = smooth(np.abs(v) - 1, 0.18)
    nx, ny = x / (r + 1e-6) * v, y / (r + 1e-6) * v
    light = np.clip(0.42 + 0.5 * (-0.62 * nx + 0.78 * ny) + 0.28 * np.sqrt(np.clip(1 - v ** 2, 0, 1)), 0.1, 1)
    u = f * 44
    scales = 0.5 + 0.5 * np.cos(2 * np.pi * (u + v * 0.55)) * np.cos(2 * np.pi * (u - v * 0.55))
    ring = body * light * (0.4 + 0.75 * scales)
    # Cabeza: muerde la punta de la cola.
    hx, hy = radius * np.cos(start), radius * np.sin(start)
    tx, ty = -np.sin(start), np.cos(start)
    along, across = (x - hx) * tx + (y - hy) * ty, (x - hx) * ty - (y - hy) * tx
    shape = np.hypot((along - 0.02) / 0.19, across / (0.118 - 0.22 * np.clip(along, 0, 0.2)))
    head = smooth(shape - 1, 0.12)
    shade = np.clip(0.95 - 0.5 * shape ** 2 + 0.25 * across / 0.1, 0.25, 1)
    mouth = smooth(np.abs(across + 0.022) - 0.014, 0.012) * (along > 0.05)
    eye = smooth(np.hypot(along - 0.03, across - 0.048) - 0.02, 0.012)
    halo = smooth(shape - 1.32, 0.1)
    return np.where(head > 0.5, shade * (1 - 0.95 * mouth) * (1 - eye), ring * (1 - halo))


def sun(x, y):
    r, th = np.hypot(x, y), np.arctan2(y, x)
    ball = smooth(r - 0.115, 0.012) * np.clip(1.05 - 0.55 * np.hypot(x + 0.04, y - 0.05) / 0.115, 0.45, 1)
    k = th * 6 / np.pi + 0.5
    near = np.abs(k % 1 - 0.5) * r * np.pi / 6
    reach = np.where(np.floor(k) % 2 == 0, 0.30, 0.245)
    rays = smooth(near - 0.026 * np.clip((reach - r) / 0.12, 0, 1), 0.01) * (r > 0.155) * (r < reach)
    return np.maximum(ball, 0.85 * rays)


def scene():
    x, y = grid()
    r, th = np.hypot(x, y), np.arctan2(y, x)
    top, left, right = (0, 0.63), (-0.546, -0.315), (0.546, -0.315)
    edges = [segment(x, y, a, b) for a, b in ((top, left), (left, right), (right, top))]
    tri = np.zeros_like(x)
    for d, gain in zip(edges, (1.0, 0.62, 0.72)):
        tri = np.maximum(tri, gain * smooth(d - 0.02, 0.018))
        tri = np.maximum(tri, 0.34 * gain * smooth(np.abs(d - 0.058) - 0.006, 0.01) * (r < 0.6))
    ticks = smooth(np.abs((th * 36 / np.pi) % 1 - 0.5) * r * np.pi / 36 - 0.006, 0.01) * (np.abs(r - 0.685) < 0.022)
    rim = 0.4 * smooth(np.abs(r - 0.655) - 0.005, 0.01) + 0.38 * ticks
    moon = smooth(np.hypot(x + 0.41, y - 0.27) - 0.085, 0.012) * (1 - smooth(np.hypot(x + 0.375, y - 0.29) - 0.075, 0.012))
    star_r, star_t = np.hypot(x - 0.41, y - 0.27), np.arctan2(y - 0.27, x - 0.41)
    star = smooth(star_r - 0.03 - 0.065 * np.abs(np.cos(2 * star_t)) ** 6, 0.015)
    gold = sun(x, y)
    base = np.maximum.reduce([serpent(x, y), tri, rim, 0.85 * moon, 0.85 * star, gold])
    bar = smooth(np.abs(y - 0.31) - 0.011, 0.014) * (np.abs(x) < 0.34)
    dots = np.maximum.reduce([smooth(np.hypot(x - a, y - b) - 0.05, 0.02) for a, b in (top, left, right)])
    return to_cells(base), to_cells(gold) > 0.12, to_cells(np.maximum(bar, dots))


BASE, GOLD, HIDDEN = scene()
DITHER = np.random.default_rng(17).random((ROWS, COLS))
_y, _x = np.mgrid[0:ROWS, 0:COLS]
SECTOR = (((np.pi / 2 - np.arctan2(ROWS / 2 - _y, (_x - COLS / 2) * CW / CH)) % (2 * np.pi)) / (2 * np.pi) * SECTORS).astype(int) % SECTORS


def state(field, gain):
    lum = np.clip(np.clip(field * 1.25, 0, 1) ** 0.8 * gain, 0, 1)
    fg = field > 0.045
    glyph = np.rint(np.clip(lum + (DITHER - 0.5) * 0.06, 0, 1) * (len(leopardo.RAMP) - 1)).astype(int)
    level = np.rint((0.2 + 0.8 * lum) * (leopardo.LEVELS - 1)).astype(int)
    return np.where(fg, glyph, 0), level


def body(fondo="#0b0906"):
    glyph, _ = state(BASE, 1.12)
    oculto, _ = state(HIDDEN, 1)
    return (f'<defs>{leopardo.LUZ}<radialGradient id="o"><stop stop-color="{fondo}" stop-opacity=".6"/><stop offset="1" stop-color="{fondo}" stop-opacity="0"/></radialGradient></defs>'
            f'<g class="leo"><g filter="url(#z)">{leopardo.dibujar(glyph, ~GOLD)}</g><circle class="gira" cx="210" cy="60" r="150" fill="url(#o)"/>'
            f'<g class="sun">{leopardo.dibujar(glyph, GOLD)}</g><g class="veil">{leopardo.dibujar(oculto, HIDDEN > 0.12)}</g></g>')


def css(ink, gold):
    """El brillo es transparencia, así el mismo dibujo sirve en oscuro y en claro."""
    return leopardo.LETRA + (
        f".leo{{fill:{ink}}}.sun,.veil{{fill:{gold}}}"
        f"@keyframes gira{{0%{{opacity:1}}to{{opacity:1;transform:rotate(1turn)}}}}"
        f".gira{{opacity:0;transform-origin:210px 210px;animation:gira 8s steps(48) 6}}"
        "@keyframes sun{from{opacity:.62}to{opacity:1}}.sun{animation:sun 4s steps(12) 12 alternate}"
        "@keyframes veil{0%,58%,82%,100%{opacity:0}66%,73%{opacity:.8}}.veil{opacity:0;animation:veil 24s steps(12) 2}")
