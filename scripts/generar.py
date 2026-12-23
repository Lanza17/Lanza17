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

sys.path.append(str(Path(__file__).resolve().parent.parent / "sitio"))
import chip  # noqa: E402
import pelaje  # noqa: E402

CW, LH, FS, PAD = 9, 18, 15, 28
OUT = Path(__file__).resolve().parent.parent / ".github" / "assets"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
PALETTES = {
    "dark": dict(bg="#0b0906", t="#efe6d6", d="#6b593d", a="#f5a524", b="#fff9ee", m="#b5a488"),
    "light": dict(bg="#faf6ee", t="#2b241a", d="#b9a882", a="#985200", b="#120d06", m="#665840"),
}
COPY = {
    "en": dict(hook=["I direct", "AI agents.", "Then I measure", "what they ship."],
               who=["Agustín Lanza, developer and IT technician.", "Remote, from Patagonia."],
               cta="[ Visit my site ]", foot="This is not a video. It falls asleep on its own."),
    "es": dict(hook=["Dirijo", "agentes de IA.", "Después mido", "lo que entregan."],
               who=["Agustín Lanza, desarrollador y técnico en IT.", "En remoto, desde la Patagonia."],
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


TW, TH = pelaje.COLUMNAS * 7.2, pelaje.FILAS * 14.4
HERO_CSS = (
    ".fur{fill:#2b2218}.chip{fill:#b98532}.fur,.chip,.laser{font-family:Consolas,'DejaVu Sans Mono',Menlo,'Liberation Mono',monospace;font-size:12px}"
    # Todo termina solo: respira diez veces, cierra los ojos y no se dibuja nada más.
    ".hi,.lo{animation-iteration-count:10}@keyframes sleep{to{opacity:.08}}"
    ".blink{animation:blink 6.5s ease-in-out 4,sleep 2s 27s forwards}"
    ".laser{fill:#f5a524}@keyframes burn{from{transform:translateY(-380px)}}.burn{animation:burn 2.4s steps(60)}"
    "@keyframes tour{0%{transform:translate(var(--a))}33%{transform:translate(var(--b))}66%{transform:translate(var(--c))}}"
    ".lens{animation:tour 26s ease-in-out}")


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


def leopard(x, y, k):
    w, h = 396, 364
    laser = html.escape(("-=+*#%@%#*+=" * 6)[:56])
    return (f'<svg x="{x}" y="{y}" width="{w * k:g}" height="{h * k:g}" viewBox="66 54 {w} {h}">'
            f'<g>{leopardo.body()}</g><g transform="translate(0 {h + 16})"><g class="burn">'
            f'<rect x="66" y="54" width="{w}" height="{h}" fill="{PALETTES["dark"]["bg"]}"/>'
            f'<text class="laser" x="66" y="62" textLength="{w}">{laser}</text></g></g></svg>')


def page(w, h, lens, stops, shades, body, label):
    p = PALETTES["dark"]
    css = "".join(f".{k}{{fill:{p[k]}}}" for k in "tdabm") + leopardo.css() + HERO_CSS + leopardo.REDUCED
    (x, y, r), (a, b, c) = lens, [f"{i}px,{j}px" for i, j in stops]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{html.escape(label)}"><style>{css}</style><defs>'
            '<filter id="soft" color-interpolation-filters="sRGB" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>'
            '<radialGradient id="g"><stop offset=".45" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
            f'<circle class="lens" cx="{x}" cy="{y}" r="{r}" fill="url(#g)" style="--a:{a};--b:{b};--c:{c}"/></mask>'
            f'<clipPath id="k"><rect width="{w}" height="{h}" rx="6"/></clipPath></defs>'
            f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{p["bg"]}"/>{tiles(pelaje.mosaico(), w, h, "fur")}'
            f'<g mask="url(#m)"><rect width="{w}" height="{h}" fill="{p["bg"]}"/>{tiles(chip.mosaico(), w, h, "chip")}</g>'
            f'{"".join(shade(*s) for s in shades)}<g font-family="{FONT}">{body}</g></g></svg>\n')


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
        svg = re.sub(r"<text[^>]*>(This is not a video|No es un video)[^<]*</text>", "", svg)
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
    files = {"leopardo.svg": leopardo.standalone()}
    for p in PALETTES:
        files[f"sello-{p}.svg"] = signature(p)
    for lang, c in COPY.items():
        files[f"hero-{lang}.svg"] = hero(c)
        files[f"hero-{lang}-mobile.svg"] = hero_mobile(c)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
    still(files["sello-dark.svg"], OUT / "sello.png")
    for lang in COPY:
        still(files[f"hero-{lang}.svg"], OUT / f"hero-{lang}.png")
        still(files[f"hero-{lang}-mobile.svg"], OUT / f"hero-{lang}-mobile.png")


if __name__ == "__main__":
    main()
