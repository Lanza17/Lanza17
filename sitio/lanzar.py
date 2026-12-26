"""Escribe RELEASE.nfo con cifras medidas y SHA256SUMS con la huella de cada archivo.

  python lanzar.py              escribe los dos
  python lanzar.py --comprobar  falla si algun archivo cambio

En Linux tambien sirve: sha256sum -c SHA256SUMS
"""
import gzip
import hashlib
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SUMAS = RAIZ / "SHA256SUMS"
VERSION = "1.9.0"
AFUERA = {".git", "__pycache__", ".venv", "SHA256SUMS"}


def huellas():
    rutas = sorted((p for p in RAIZ.rglob("*") if p.is_file() and not AFUERA & set(p.relative_to(RAIZ).parts)),
                   key=lambda p: p.relative_to(RAIZ).as_posix())
    return "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(RAIZ).as_posix()}\n" for p in rutas)


def nfo():
    filas = [("VERSION", VERSION), ("LICENCIA", "MIT"), None]
    for nombre, ruta in (("ESPANOL", "index.html"), ("INGLES", "en/index.html")):
        datos = (RAIZ / "docs" / ruta).read_bytes()
        filas.append((nombre, f"{len(datos):,} bytes".replace(",", ".") + f", {len(gzip.compress(datos, 6, mtime=0)) / 1000:.0f} KB comprimida"))
    filas += [("ARCHIVOS", "1 por pagina"), ("JAVASCRIPT", "solo en vivo/ y manchas/"), ("FUENTE", "ASCII puro"), None,
              ("LENGUAJE", "Zarpa, en sitio.zarpa"), ("COMPROBAR", "python construir.py --comprobar"), ("ATACAR", "python pruebas.py"), ("HUELLAS", "python lanzar.py --comprobar"),
              ("VOLVER", "Volver.ps1 -WhatIf")]
    ancho = 60
    out = ["+-[ LANZA17 ]" + "-" * (ancho - 14) + "+", "|" + " " * (ancho - 2) + "|"]
    for f in filas:
        out.append(f"|  {f'{f[0]:<12}{f[1]}' if f else '':<{ancho - 4}}|")
    out += ["|" + " " * (ancho - 2) + "|", "+" + "-" * (ancho - 2) + "+", "", "medilo", ""]
    return "\n".join(out)


def main():
    if "--comprobar" in sys.argv[1:]:
        viejas, nuevas = set(SUMAS.read_text("ascii").splitlines()), set(huellas().splitlines())
        for linea in sorted(viejas ^ nuevas, key=lambda x: x[66:]):
            print("esperado" if linea in viejas else "actual  ", linea)
        if viejas != nuevas:
            sys.exit("Hay archivos que no coinciden con SHA256SUMS.")
        print(f"{len(nuevas)} archivos coinciden con SHA256SUMS.")
        return
    (RAIZ / "RELEASE.nfo").write_bytes(nfo().encode("ascii"))
    SUMAS.write_bytes(huellas().encode("ascii"))
    print(nfo())


if __name__ == "__main__":
    main()
