"""Lo que comparten la portada y las secciones: colores, letra, pelaje y chip de fondo."""
import html
import sys
from math import ceil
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
FONDO_CSS = ("text{white-space:pre}.fur{fill:#17130d}.chip{fill:#5c451f}.fur,.chip,.laser{"
             "font-family:Consolas,'DejaVu Sans Mono',Menlo,'Liberation Mono',monospace;font-size:12px}")
SUAVE = ('<filter id="soft" color-interpolation-filters="sRGB" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>'
         '<radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>')


MEDIO = 24  # renglones que se escriben; el resto se arma corriendolos media vuelta


def tiles(rows, w, h, cls):
    """El mosaico del sitio: se escribe un pedazo y se repite con <use>, corrido como los ladrillos."""
    alto = MEDIO * 14.4
    filas = "".join(f'<text y="{(j + 1) * 14.4:g}" textLength="{TW:g}">{html.escape(f, quote=False)}</text>'
                    for j, f in enumerate(rows[:min(MEDIO, ceil(h / 14.4))]))
    copias = "".join(f'<use href="#{cls}" x="{(i - j % 2 / 2) * TW:g}" y="{j * alto:g}"/>'
                     for j in range(ceil(h / alto)) for i in range(ceil(w / TW + j % 2 / 2)) if i or j)
    return f'<g class="{cls}"><g id="{cls}">{filas}</g>{copias}</g>'


def shade(zonas):
    """Apaga el fondo detras de los textos para que siempre se lean. Un solo trazo y un solo desenfoque."""
    d = "".join(f"M{x:g} {y:g}h{w:g}v{h:g}h-{w:g}z" for x, y, w, h in zonas)
    return f'<path d="{d}" fill="{PALETTES["dark"]["bg"]}" filter="url(#soft)"/>'


def words(x, y, text, size, color, bold=True):
    return (f'<text x="{x}" y="{y}" class="{color}" font-size="{size}" textLength="{len(text) * size * .6:.0f}"'
            f'{" font-weight=" + chr(34) + "700" + chr(34) if bold else ""}>{html.escape(text)}</text>')
