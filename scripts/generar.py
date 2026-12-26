"""Genera todos los SVG del perfil y los banners de repositorio.

  python generar.py                                   perfil completo en .github/assets
  python generar.py banner mi-repo "Que resuelve"     banner del repo, oscuro y claro
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

import leopardo
import manchas
import reactivo
import secciones
import sello
import victory
from lienzo import FONT, FONDO_CSS, PALETTES, SUAVE, chip, pelaje, shade, tiles, words

CW, LH, FS, PAD = 9, 18, 15, 28
OUT = Path(__file__).resolve().parent.parent / ".github" / "assets"

COPY = {
    "en": dict(hook=["I direct", "AI agents.", "Then I measure", "what they ship."],
               who=["Agust\xedn Lanza, developer and IT technician.", "Remote, from Patagonia."],
               cta="[ Visit my site ]", foot="This is not a video. It falls asleep on its own."),
    "es": dict(hook=["Dirijo", "agentes de IA.", "Despu\xe9s mido", "lo que entregan."],
               who=["Agust\xedn Lanza, desarrollador y t\xe9cnico en IT.", "En remoto, desde la Patagonia."],
               cta="[ Entrar a mi sitio ]", foot="No es un video. Se duerme solo."),
}


class Sheet:
    def __init__(self, cols, rows, pad=PAD):
        self.w, self.h, self.pad, self.out = cols * CW + 2 * pad, rows * LH + 2 * pad, pad, []

    def put(self, x, y, text, color="t", cls="", style=""):
        for m in re.finditer(r"\S+(?: \S+)*", text):
            st = f' style="{style}"' if style else ""
            self.out.append(
                f'<text x="{self.pad + (x + m.start()) * CW}" y="{self.pad + y * LH + 14}" '
                f'textLength="{len(m.group()) * CW}" class="{(color + " " + cls).strip()}"{st}>'
                f"{html.escape(m.group(), quote=False)}</text>")

    def box(self, x, y, w, h, title):
        self.put(x, y, "+-", "d")
        self.put(x + 2, y, f"[ {title} ]", "a")
        self.put(x + 6 + len(title), y, "-" * (w - 7 - len(title)) + "+", "d")
        self.put(x, y + h - 1, "+" + "-" * (w - 2) + "+", "d")
        for j in range(1, h - 1):
            self.put(x, y + j, "|", "d")
            self.put(x + w - 1, y + j, "|", "d")

    def svg(self, palette, label, extra_css=""):
        p = PALETTES[palette]
        css = "".join(f".{k}{{fill:{p[k]}}}" for k in "tdabm") + (
            ".a,.b{font-weight:700}@keyframes in{from{opacity:0}}.in{animation:in .6s ease-out both}"
            "@keyframes glow{from{opacity:.45}to{opacity:1}}.glow{animation:glow 2.4s ease-in-out infinite alternate}"
            ) + extra_css + leopardo.REDUCED
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{html.escape(label)}"><style>{css}</style>'
                f'<rect width="100%" height="100%" rx="6" fill="{p["bg"]}"/>'
                f'<g font-family="{FONT}" font-size="{FS}">' + "\n".join(self.out) + "</g></svg>\n")


HERO_CSS = (
    FONDO_CSS +
    # Todo termina solo: la sombra pasa cinco veces, cierra los ojos y no se dibuja nada mas.
    "@keyframes sleep{to{opacity:.08}}"
    ".blink{animation:blink 6.5s steps(5) 4,sleep 2s steps(16) 27s forwards}"
    ".laser{fill:#f5a524}@keyframes burn{from{transform:translateY(-380px)}}.burn{animation:burn 2.4s steps(60)}"
    "@keyframes tour{0%{transform:translate(var(--a))}33%{transform:translate(var(--b))}66%{transform:translate(var(--c))}}"
    ".lens{opacity:.5;animation:tour 27s steps(90),borra 27s steps(81)}@keyframes borra{0%,70%{opacity:1}}")


def ascii_puro(texto):
    """Cada archivo sale en ASCII: lo que no entra va como entidad y el navegador muestra lo mismo."""
    return texto.encode("ascii", "xmlcharrefreplace")


def leopard(x, y, k):
    w, h = 396, 364
    laser = html.escape(("-=+*#%@%#*+=" * 6)[:56])
    return (f'<svg x="{x}" y="{y}" width="{w * k:g}" height="{h * k:g}" viewBox="66 54 {w} {h}">'
            f'<g>{leopardo.body(PALETTES["dark"]["bg"])}</g><g transform="translate(0 {h + 16})"><g class="burn">'
            f'<rect x="66" y="54" width="{w}" height="{h}" fill="{PALETTES["dark"]["bg"]}"/>'
            f'<text class="laser" x="66" y="62" textLength="{w}">{laser}</text></g></g></svg>')


def page(w, h, lens, stops, shades, body, label):
    p = PALETTES["dark"]
    css = "".join(f".{k}{{fill:{p[k]}}}" for k in "tdabm") + leopardo.css() + HERO_CSS + leopardo.REDUCED
    (x, y, r), (a, b, c) = lens, [f"{i}px,{j}px" for i, j in stops]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{html.escape(label)}"><style>{css}</style><defs>'
            f'{SUAVE}'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<circle class="lens" cx="{x}" cy="{y}" r="{r}" fill="url(#g)" style="--a:{a};--b:{b};--c:{c}"/></mask>'
            f'<clipPath id="k"><rect width="{w}" height="{h}" rx="6"/></clipPath></defs>'
            f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{p["bg"]}"/>{tiles(pelaje.mosaico(), w, h, "fur")}'
            f'<g mask="url(#m)"><rect width="{w}" height="{h}" fill="{p["bg"]}"/>{tiles(chip.mosaico(), w, h, "chip")}</g>'
            f'{shade(shades)}<g font-family="{FONT}">{body}</g></g></svg>\n')


def hero(c):
    size = 36
    body = words(40, 48, "LANZA17", 16, "a")
    body += "".join(words(40, 132 + i * 44 + (i > 1) * 14, t, size, "b") for i, t in enumerate(c["hook"]))
    body += "".join(words(40, 332 + i * 24, t, 14, "t", False) for i, t in enumerate(c["who"]))
    body += words(40, 408, c["cta"], 16, "a") + words(448, 502, c["foot"], 13, "m", False)
    body += leopard(448, 60, 1.12) + words(40, 536, " ".join(["||"] * 33)[:93], 15, "d", False)
    shades = [(26, 28, 100, 28), (26, 92, 350, 206), (26, 312, 396, 56), (26, 380, 236, 44), (470, 80, 410, 380), (440, 484, 410, 28)]
    return page(920, 560, (330, 430, 180), [(-20, -330), (90, -390), (-290, -10)], shades, body, " ".join(c["hook"]))


def hero_mobile(c):
    body = words(20, 34, "LANZA17", 16, "a") + leopard(20, 56, .96)
    body += "".join(words(20, 452 + i * 40 + (i > 1) * 10, t, 33, "b") for i, t in enumerate(c["hook"]))
    body += "".join(words(20, 628 + i * 24, t, 13.5, "t", False) for i, t in enumerate(c["who"]))
    body += words(20, 704, c["cta"], 18, "a")
    shades = [(10, 16, 92, 28), (60, 70, 320, 330), (10, 420, 350, 180), (10, 610, 390, 56), (10, 676, 262, 46)]
    return page(420, 740, (310, 690, 150), [(-250, -600), (30, -560), (-240, -290)], shades, body, " ".join(c["hook"]))


def seal(x, y, size, palette):
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 {sello.SIZE} {sello.SIZE}">{sello.body(PALETTES[palette]["bg"])}</svg>'


def seal_css(palette):
    p = PALETTES[palette]
    return sello.css(p["b"], p["a"])


def banner(name, tagline, palette):
    if len(name) > 44 or len(tagline) > 48:
        raise SystemExit("M\xe1ximo: 44 caracteres para el nombre y 48 para la frase.")
    s = Sheet(92, 20, 20)
    s.box(0, 0, 92, 20, "LANZA17")
    s.out.append(f'<text x="{s.pad + 4 * CW}" y="{s.pad + 9 * LH + 4}" class="b" font-size="{FS * 1.6 if len(name) <= 28 else FS}">'
                 f"{html.escape(name)}</text>")
    s.put(4, 11, tagline)
    s.out.append(seal(s.pad + 53 * CW, s.pad + 14, 332, palette))
    return s.svg(palette, f"{name}. {tagline}", seal_css(palette))


STILL = "*{animation:none!important}.veil{opacity:.8!important}"


def find_browser():
    names = ["google-chrome", "chromium", "chrome", "msedge"]
    roots = [os.environ.get(v, "") for v in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData")]
    paths = [Path(r) / t for r in roots if r for t in
             ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")]
    return next(filter(None, map(shutil.which, names)), None) or next((str(p) for p in paths if p.exists()), None)


def tintas():
    """Las 16 tintas del PNG: transparente, fondo, y cada color del perfil en sus pasos hacia el fondo."""
    p, rgb = PALETTES["dark"], lambda c: np.array([int(c[k:k + 2], 16) for k in (1, 3, 5)])
    pasos = {p["b"]: (.14, .28, .44, .6, .78, 1), p["a"]: (.35, .65, 1), "#4ade80": (.5, 1), "#17130d": (1,), "#5c451f": (.4,), p["d"]: (1,)}
    fondo = rgb(p["bg"])
    return np.array([fondo, fondo] + [fondo + (rgb(c) - fondo) * k for c, ks in pasos.items() for k in ks])


def reducir(imagen):
    """Cada pixel pasa a la tinta mas cercana: medio byte por pixel, sin tramado."""
    px, paleta = np.asarray(imagen).astype(int), tintas()
    codigo = px[..., 0] << 16 | px[..., 1] << 8 | px[..., 2]
    colores, donde = np.unique(codigo, return_inverse=True)
    rgb = np.stack([colores >> 16, colores >> 8 & 255, colores & 255], 1)
    cerca = ((rgb[:, None] - paleta[None, 1:]) ** 2).sum(2).argmin(1) + 1
    indice = np.where(px[..., 3] < 128, 0, cerca[donde.reshape(codigo.shape)]).astype(np.uint8)
    salida = Image.fromarray(indice, "P")
    salida.putpalette(paleta.round().astype(np.uint8).tobytes())
    return salida


def still(svg, target):
    """Imagen fija para navegadores que bloquean SVG, como Tor en el nivel Mas seguro."""
    browser = find_browser()
    if not browser:
        print(f"Sin Chrome ni Edge: no se gener\xf3 {target.name}")
        return
    w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
    # Chrome recorta las ventanas muy chicas: se captura de mas y se corta.
    with tempfile.TemporaryDirectory() as tmp:
        source, shot = Path(tmp) / "a.svg", Path(tmp) / "a.png"
        svg = re.sub(r"<text[^>]*>(This is not a video|No es un video)[^<]*</text>", "", svg)
        source.write_bytes(ascii_puro(svg.replace("</style>", STILL + "</style>", 1)))
        subprocess.run([browser, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1.5",
                        "--default-background-color=00000000", f"--user-data-dir={tmp}/p", f"--window-size={max(w, 500)},{max(h, 500)}",
                        *(["--no-sandbox"] if sys.platform == "linux" else []),
                        f"--screenshot={shot}", source.as_uri()], capture_output=True, check=True)
        reducir(Image.open(shot).convert("RGBA").crop((0, 0, w * 3 // 2, h * 3 // 2))).save(target, optimize=True, bits=4, transparency=0)


def main():
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) == 4 and sys.argv[1] == "banner":
        for p in PALETTES:
            (OUT / f"{sys.argv[2]}-{p}.svg").write_bytes(ascii_puro(banner(sys.argv[2], sys.argv[3], p)))
        still(banner(sys.argv[2], sys.argv[3], "dark"), OUT / f"{sys.argv[2]}.png")
        return
    files = {"leopardo.svg": leopardo.standalone()}
    for lang, c in COPY.items():
        files[f"hero-{lang}.svg"] = hero(c)
        files[f"hero-{lang}-mobile.svg"] = hero_mobile(c)
    files |= secciones.todas() | victory.todas() | manchas.todas()
    fijas = {n.replace(".svg", ".png"): t for n, t in files.items() if n != "leopardo.svg"} | reactivo.fijas()
    files |= {n: t for n, t in reactivo.todas().items() if not n.startswith("nada-")}
    for name, text in files.items():
        (OUT / name).write_bytes(ascii_puro(text))
    with ThreadPoolExecutor(3) as cola:
        list(cola.map(lambda f: still(f[1], OUT / f[0]), fijas.items()))
    for lang, nombre in (("en", "README.md"), ("es", "README.es.md")):
        ruta = OUT.parent.parent / nombre
        antes, _, resto = ruta.read_text(encoding="utf-8").partition("<!-- reactivo -->\n")
        despues = resto.partition("<!-- /reactivo -->")[2]
        ruta.write_bytes(ascii_puro(f"{antes}<!-- reactivo -->\n{reactivo.bloque(lang)}<!-- /reactivo -->{despues}"))


if __name__ == "__main__":
    main()
