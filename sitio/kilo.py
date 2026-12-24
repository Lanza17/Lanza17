"""El sitio en 1 KB: una pagina completa por idioma que nunca pasa de 1.024 bytes en disco.

Incluye el leopardo, reducido del mismo retrato. Si un texto nuevo no entra, no compila.
"""
import html

import numpy as np

import capas
import leopardo

LIMITE = 1024
FILAS, COLUMNAS = 15, 30
CARA = np.s_[8:54, 11:76]
RAMPA = " .:=*#@"
ESTILO = ("body{background:#0b0906;color:#efe6d6;font:1em/1.5 monospace;max-width:38ch;margin:8vh auto}"
          "pre{line-height:1.15}h1{font-size:1.4em}a,b{color:#4ade80}")


def retrato():
    """Promedia el brillo del retrato por zona. Los ojos quedan en <b>, que se pinta de verde."""
    corte = np.s_[:, capas.IZQUIERDA:capas.IZQUIERDA + capas.COLUMNAS]
    luz, iris = (m[corte][CARA] for m in (leopardo.state(1.10)[0] * leopardo.FG, leopardo.IRIS & leopardo.FG))
    ys, xs = (np.linspace(0, n, m + 1).astype(int) for n, m in zip(luz.shape, (FILAS, COLUMNAS)))
    zona = lambda m, y, x: m[ys[y]:ys[y + 1], xs[x]:xs[x + 1]]
    medio = np.array([[zona(luz, y, x).mean() for x in range(COLUMNAS)] for y in range(FILAS)])
    tono = (np.clip(medio / np.percentile(medio, 97), 0, 1) * (len(RAMPA) - .01)).astype(int)
    return "\n".join("".join("<b>o</b>" if zona(iris, y, x).any() else RAMPA[tono[y, x]] for x in range(COLUMNAS)).rstrip()
                     for y in range(FILAS))


def pagina(lang, t, correo):
    otro, entera = ("../en/1k/", "../") if lang == "es" else ("../../1k/", "../")
    return (f"<!DOCTYPE html><html lang={lang}><meta name=viewport content=width=device-width><title>LANZA17</title>"
            f"<style>{ESTILO}</style><pre aria-hidden=true>\n{retrato()}</pre>"
            f"<h1>{t['h1'][0]}</h1><p>{t['kilo_p']}<p><a href=mailto:{correo}>{t['cta']}</a> "
            f"<a href={entera}>{t['kilo_mas']}</a> <a href={otro}>{t['otro']}</a>")
