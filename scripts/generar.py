"""Genera todos los SVG del perfil y los banners de repositorio.

  python generar.py                                   perfil completo en .github/assets
  python generar.py banner mi-repo "Qué resuelve"     banner del repo, oscuro y claro
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

import leopardo
import sello

CW, LH, FS, PAD = 9, 18, 15, 28
GIF_KB = 1209  # assets/ascii-hero.gif: 1.209.186 bytes
OUT = Path(__file__).resolve().parent.parent / ".github" / "assets"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
PALETTES = {
    "dark": dict(bg="#0b0906", t="#efe6d6", d="#6b593d", a="#f5a524", b="#fff9ee", m="#b5a488"),
    "light": dict(bg="#faf6ee", t="#2b241a", d="#b9a882", a="#985200", b="#120d06", m="#665840"),
}
COPY = {
    "en": dict(
        hook=["I direct AI agents.", "Then I measure what they ship."], proof="THIS LEOPARD, SAME PORTRAIT",
        facts=["2,723 characters of real text.", "0 images. 0 JavaScript."], cta=["> see how it is built", "> write to me"],
        racing=["VR racing game.", "In development."], stack=[("RUST", "systems"), ("PYTHON", "tooling"),
        ("SVG + CSS", "this page"), ("AI AGENTS", "every day")], contact="CONTACT",
        place=["Patagonia, Argentina", "Remote, worldwide"]),
    "es": dict(
        hook=["Dirijo agentes de IA.", "Después mido lo que entregan."], proof="ESTE LEOPARDO, MISMO RETRATO",
        facts=["2.723 caracteres de texto real.", "0 imágenes. 0 JavaScript."], cta=["> ver cómo está hecho", "> escribime"],
        racing=["Juego de carreras en VR.", "En desarrollo."], stack=[("RUST", "sistemas"), ("PYTHON", "herramientas"),
        ("SVG + CSS", "esta página"), ("AGENTES IA", "todos los días")], contact="CONTACTO",
        place=["Patagonia, Argentina", "Remoto, todo el mundo"]),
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

    def bar(self, x, y, label, filled, value, color="t", width=20):
        """Barra ASCII que se llena carácter por carácter, una sola vez."""
        self.put(x, y, f"{label} [", color)
        x0 = x + len(label) + 2
        for i in range(width):
            on = i < filled
            self.put(x0 + i, y, "#" if on else ".", color if on else "d", "in", f"animation-delay:{.3 + i * .05:.2f}s")
        self.put(x0 + width, y, f"] {value}", color)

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


def screen(x, y, w, h):
    return (f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="66 54 {w} {h}">'
            f'<rect x="66" y="54" width="{w}" height="{h}" class="crt"/>{leopardo.body()}</svg>')


def proof(s, x, y, c, kb):
    s.put(x, y, c["proof"], "m")
    s.bar(x, y + 1, "GIF", 20, f"{GIF_KB} KB")
    s.bar(x, y + 2, "SVG", max(1, round(20 * kb / GIF_KB)), f"{kb:>4} KB", "a")


def hero(c, palette, kb):
    s = Sheet(92, 31)
    pins = " ".join(["||"] * 30)
    s.put(1, 0, pins, "d")
    s.put(1, 30, pins, "d")
    s.box(0, 1, 45, 22, "LANZA17")
    s.put(3, 4, c["hook"][0], "b")
    s.put(3, 5, c["hook"][1], "b")
    proof(s, 3, 8, c, kb)
    for i, fact in enumerate(c["facts"]):
        s.put(3, 12 + i, fact)
    s.put(3, 16, c["cta"][0], "b")
    s.put(3, 18, c["cta"][1], "b")
    s.box(46, 1, 46, 22, "CRT-01")
    s.out.append(screen(PAD + 47 * CW, PAD + 2 * LH, 44 * CW, 20 * LH))
    s.box(0, 23, 30, 7, "META RACING")
    s.put(3, 25, c["racing"][0], "b")
    s.put(3, 26, c["racing"][1], "m")
    s.box(31, 23, 30, 7, "STACK")
    for i, (k, v) in enumerate(c["stack"]):
        s.put(33, 25 + i, k, "a")
        s.put(44, 25 + i, v)
    s.box(62, 23, 30, 7, c["contact"])
    s.put(65, 25, "AGUSTÍN LANZA", "b")
    for i, line in enumerate(c["place"]):
        s.put(65, 26 + i, line, "m")
    return s.svg(palette, " ".join(c["hook"]), leopardo.css())


def hero_mobile(c, kb):
    s = Sheet(44, 34, 12)
    s.out.append(screen(12, 12, 44 * CW, 20 * LH))
    s.put(1, 21, "LANZA17", "a")
    s.put(1, 23, c["hook"][0], "b")
    s.put(1, 24, c["hook"][1], "b")
    proof(s, 1, 27, c, kb)
    s.put(1, 31, c["facts"][0])
    s.put(1, 32, c["facts"][1])
    return s.svg("dark", " ".join(c["hook"]), leopardo.css())


def seal(x, y, size):
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 {sello.SIZE} {sello.SIZE}">{sello.body()}</svg>'


def seal_css(palette):
    p = PALETTES[palette]
    return sello.css(p["bg"], p["b"], p["a"])


def signature(palette):
    s = Sheet(40, 20, 12)
    s.out.append(seal(12, 12, 360))
    return s.svg(palette, "LANZA17", seal_css(palette))


def banner(name, tagline, palette):
    if len(name) > 44 or len(tagline) > 48:
        raise SystemExit("Máximo: 44 caracteres para el nombre y 48 para la frase.")
    s = Sheet(92, 20, 20)
    s.box(0, 0, 92, 20, "LANZA17")
    s.out.append(f'<text x="{s.pad + 4 * CW}" y="{s.pad + 9 * LH + 4}" class="b" font-size="{FS * 1.6 if len(name) <= 28 else FS}">'
                 f"{html.escape(name)}</text>")
    s.put(4, 11, tagline)
    s.out.append(seal(s.pad + 53 * CW, s.pad + 14, 332))
    return s.svg(palette, f"{name}. {tagline}", seal_css(palette))


STILL = ("*{animation:none!important}.hi,.shi{opacity:1!important}.lo,.slo{opacity:0!important}"
         ".veil{opacity:.8!important}")


def find_browser():
    names = ["google-chrome", "chromium", "chrome", "msedge"]
    roots = [os.environ.get(v, "") for v in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData")]
    paths = [Path(r) / t for r in roots if r for t in
             ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")]
    return next(filter(None, map(shutil.which, names)), None) or next((str(p) for p in paths if p.exists()), None)


def still(svg, target):
    """Imagen fija para navegadores que bloquean SVG, como Tor en el nivel Más seguro."""
    browser = find_browser()
    if not browser:
        print(f"Sin Chrome ni Edge: no se generó {target.name}")
        return
    w, h = re.search(r'width="(\d+)" height="(\d+)"', svg).groups()
    with tempfile.TemporaryDirectory() as tmp:
        source, shot = Path(tmp) / "a.svg", Path(tmp) / "a.png"
        svg = svg.replace("0 images. 0 JavaScript.", "Still version.").replace("0 imágenes. 0 JavaScript.", "Versión fija.")
        svg = re.sub(r'textLength="\d+"( class="t">(?:Still version|Versión fija)\.)', r"\1", svg)
        source.write_text(svg.replace("</style>", STILL + "</style>", 1), encoding="utf-8")
        subprocess.run([browser, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--default-background-color=00000000", f"--user-data-dir={tmp}/p", f"--window-size={w},{h}",
                        *(["--no-sandbox"] if sys.platform == "linux" else []),
                        f"--screenshot={shot}", source.as_uri()], capture_output=True, check=True)
        Image.open(shot).convert("RGBA").quantize(48).save(target, optimize=True)


def main():
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) == 4 and sys.argv[1] == "banner":
        for p in PALETTES:
            (OUT / f"{sys.argv[2]}-{p}.svg").write_text(banner(sys.argv[2], sys.argv[3], p), encoding="utf-8")
        still(banner(sys.argv[2], sys.argv[3], "dark"), OUT / f"{sys.argv[2]}.png")
        return
    leo = leopardo.standalone()
    kb = round(len(leo.encode()) / 1000)
    files = {"leopardo.svg": leo}
    for p in PALETTES:
        files[f"sello-{p}.svg"] = signature(p)
        for lang, c in COPY.items():
            files[f"hero-{lang}-{p}.svg"] = hero(c, p, kb)
    for lang, c in COPY.items():
        files[f"hero-{lang}-mobile.svg"] = hero_mobile(c, kb)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
    still(files["sello-dark.svg"], OUT / "sello.png")
    for lang in COPY:
        still(files[f"hero-{lang}-dark.svg"], OUT / f"hero-{lang}.png")
        still(files[f"hero-{lang}-mobile.svg"], OUT / f"hero-{lang}-mobile.png")


if __name__ == "__main__":
    main()
