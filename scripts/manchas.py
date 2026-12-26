"""El leopardo de Lanza17 para el perfil, dibujado con el programa de la pagina /manchas/. Necesita Node."""
import subprocess
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "sitio" / "docs"


def dibujo(lang):
    pagina = (DOCS / ("" if lang == "es" else lang) / "manchas" / "index.html").read_text("ascii")
    programa = pagina.partition("<script>")[2].partition("const $ =")[0]
    return subprocess.run(["node", "-"], input=programa + ';console.log(dibujar("Lanza17"));',
                          capture_output=True, text=True, check=True).stdout


def todas():
    return {f"manchas-{lang}.svg": dibujo(lang) for lang in ("en", "es")}
