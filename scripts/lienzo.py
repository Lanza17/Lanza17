"""Lo que comparten la portada y las secciones: colores, letra, pelaje y chip de fondo."""
import html
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "sitio"))
import chip  # noqa: E402
import pelaje  # noqa: E402

FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
PALETTES = {
    "dark": dict(bg="#0b0906", t="#efe6d6", d="#6b593d", a="#f5a524", b="#fff9ee", m="#b5a488"),
    "light": dict(bg="#faf6ee", t="#2b241a", d="#b9a882", a="#985200", b="#120d06", m="#665840"),
}
TW, TH = pelaje.COLUMNAS * 7.2, pelaje.FILAS * 14.4
# El fondo queda apenas por encima del negro: se nota al mirarlo, no al leer.
FONDO_CSS = (".fur{fill:#17130d}.chip{fill:#5c451f}.fur,.chip,.laser{"
             "font-family:Consolas,'DejaVu Sans Mono',Menlo,'Liberation Mono',monospace;font-size:12px}")
SUAVE = ('<filter id="soft" color-interpolation-filters="sRGB" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>'
         '<radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')


def tiles(rows, w, h, cls):
    """El mismo mosaico que usa el sitio de fondo, repetido hasta cubrir el dibujo."""
    return f'<g class="{cls}">' + "".join(
        f'<text xml:space="preserve" x="{i * TW:g}" y="{(j + 1) * 14.4:g}" textLength="{TW:g}">{html.escape(rows[j % len(rows)])}</text>'
        for j in range(int(h / 14.4) + 1) for i in range(int(w / TW) + 1)) + "</g>"


def shade(x, y, w, h):
    """Apaga el fondo detrás de un texto para que siempre se lea."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PALETTES["dark"]["bg"]}" filter="url(#soft)"/>'


def words(x, y, text, size, color, bold=True):
    return (f'<text x="{x}" y="{y}" class="{color}" font-size="{size}" textLength="{len(text) * size * .6:.0f}"'
            f'{" font-weight=" + chr(34) + "700" + chr(34) if bold else ""}>{html.escape(text)}</text>')
