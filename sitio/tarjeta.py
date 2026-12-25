"""Genera la imagen que muestran LinkedIn, WhatsApp o X al compartir el enlace.

La pagina no la carga: solo la piden esas redes. Uso: python tarjeta.py
Necesita Chrome, Chromium o Edge y Pillow.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

import capas
import construir
import zarpa

QUIETO = "*,::after{animation:none!important}.arte i{display:none}div.x{z-index:2}"


def main():
    chrome = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chrome", "msedge"))), None)
    if not chrome:
        sys.exit("No encontre Chrome, Chromium ni Edge.")
    leo = capas.leopardo_partes()
    textos, _, _ = zarpa.leer((construir.RAIZ / "sitio.zarpa").read_text("ascii"))
    for lang, t in textos.items():
        cuerpo = f"""<!DOCTYPE html><meta charset="utf-8"><style>{construir.css()}.leo{{--t:{leo[0]}}}{QUIETO}
body{{width:1200px;height:630px;overflow:hidden;position:relative}}
.arte{{position:absolute;right:20px;top:12px;width:560px}}
div.x{{position:absolute;left:64px;top:150px;font:700 50px/1.16 var(--mono);letter-spacing:-.045em;color:var(--strong)}}
p{{position:absolute;left:64px;bottom:64px;font-size:24px;color:var(--gold);font-weight:700}}</style>
<div class="x">{"<br>".join(t["og"])}</div><p>Agust\u00edn Lanza</p>{construir.arte("leo", leo[1], capas.COLUMNAS, "")}"""
        with tempfile.TemporaryDirectory() as tmp:
            origen, foto = Path(tmp) / "a.html", Path(tmp) / "a.png"
            origen.write_text(cuerpo, encoding="utf-8")
            subprocess.run([chrome, "--headless=new", "--hide-scrollbars", f"--user-data-dir={tmp}/p", "--window-size=1200,630",
                            *(["--no-sandbox"] if sys.platform == "linux" else []), f"--screenshot={foto}", origen.as_uri()],
                           capture_output=True, check=True)
            Image.open(foto).convert("RGB").quantize(128, method=Image.Quantize.FASTOCTREE).save(construir.DESTINO / f"tarjeta-{lang}.png", optimize=True)


if __name__ == "__main__":
    main()
