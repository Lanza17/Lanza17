"""Toca la cancion del chip y la guarda como letras en suena.json. Uso: python tocar.py (necesita ffmpeg)

La melodia la calcula el circuito de ../silicio/contador.zarpa: en cada paso entran 5 bits y sale
cuantos estan prendidos. Ese numero elige la nota. El sitio usa el resultado guardado, asi se arma
igual en cualquier computadora, y comprueba que las notas sigan siendo las del circuito.
"""
import base64
import json
import subprocess
from pathlib import Path

import numpy as np

import vivo

DATOS = Path(__file__).parent / "suena.json"
HZ = 48000
PASO, PASOS = .27, 64
NOTAS = [0, 3, 5, 7, 10, 12]     # pentatonica menor desde la: una nota por cantidad de unos
ACORDES = [0, -4, 3, -2]
BARRAS = 16


def melodia():
    """Por cada paso: los 5 bits que entran, cuantos unos cuenta el chip y si suena la nota."""
    c, _, _ = vivo.abrir("contador")
    salidas = c.salida()
    pasos = []
    for i in range(PASOS):
        n = (i & 31) ^ (21 if i >= 32 else 0)    # la segunda vuelta entra con otros bits
        unos = sum((salidas[f"n{b}"] >> n & 1) << b for b in range(3))
        pasos.append((n, unos, bool(unos & 1) or i % 4 == 0, bool(i % 2 and unos & 2)))
    return pasos


def hz(n):
    return 110 * 2 ** (n / 12)


def voz(forma, f, dura, fuerza):
    t = np.arange(int(dura * HZ)) / HZ
    fase = f * t % 1
    onda = np.sin(2 * np.pi * fase) if forma == "seno" else 4 * np.abs(fase - .5) - 1
    ataque = .008
    env = np.where(t < ataque, t / ataque, (.0004 / fuerza) ** ((t - ataque) / (dura - ataque)))
    return fuerza * onda * env


def campana(n, dura=1.1, fuerza=.17):
    x = voz("triangulo", hz(n), dura, fuerza)
    y = voz("seno", hz(n) * 2.004, dura / 2, fuerza * .4)
    x[:len(y)] += y
    return x


def cancion():
    largo = round(PASO * PASOS * HZ)
    seca, seco = np.zeros(largo), np.random.default_rng(17)

    def sumar(x, t):
        """Lo que se pasa del final sigue en el principio: asi la vuelta no tiene corte."""
        np.add.at(seca, (np.arange(len(x)) + round(t * HZ)) % largo, x)

    for i, (_, unos, suena, golpe) in enumerate(melodia()):
        acorde = ACORDES[i >> 4]
        if i % 8 == 0:
            sumar(voz("seno", hz(acorde - 12), 1.6, .5), i * PASO)
            sumar(voz("triangulo", hz(acorde), .7, .12), i * PASO)
        if suena:
            sumar(campana(NOTAS[unos] + 12), i * PASO)
        if golpe:
            ruido = np.diff(seco.uniform(-1, 1, int(.05 * HZ) + 1))
            sumar(ruido * .05 * np.exp(-np.arange(len(ruido)) / HZ * 90), i * PASO)
    total, eco = seca.copy(), seca
    for vuelta in range(1, 6):
        eco = np.roll(eco, round(PASO * 1.5 * HZ)) * .38
        total += eco
    return total / np.abs(total).max() * .85


def espectro(x):
    """Cuanto suena cada franja en cada paso, de 0 a 9. Es la cancion de verdad, medida."""
    n = 4096
    doble = np.concatenate([x, x[:n * 2]])
    cortes = np.geomspace(50, 5000, BARRAS + 1)
    f = np.fft.rfftfreq(n, 1 / HZ)
    m = np.zeros((BARRAS, PASOS))
    for i in range(PASOS):
        a = round((i * PASO + .03) * HZ)
        p = np.abs(np.fft.rfft(doble[a:a + n] * np.hanning(n)))
        for b in range(BARRAS):
            franja = (f >= cortes[b] - 6) & (f < cortes[b + 1] + 6)
            m[b, i] = p[franja].max()
    m = np.log10(m + .5)
    m = (m - m.min(axis=1, keepdims=True)) / (np.ptp(m, axis=1, keepdims=True) + 1e-9)
    return ["".join(str(int(v * 9.99)) for v in fila) for fila in m]


def letras(x, tasa):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    orden = ["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(HZ), "-ac", "1", "-i", "-", "-c:a", "libopus", "-b:a", tasa,
             "-vbr", "constrained", "-frame_duration", "60", "-application", "audio", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-f", "webm", "pipe:1"]
    return base64.b64encode(subprocess.run(orden, input=pcm, stdout=subprocess.PIPE, check=True).stdout).decode()


def main():
    x = cancion()
    teclas = [campana(n + 12, .9, .8) for n in NOTAS]
    datos = dict(pasos=[list(map(int, p)) for p in melodia()], espectro=espectro(x),
                 cancion=letras(x, "12k"), teclas=[letras(t, "12k") for t in teclas])
    DATOS.write_text(json.dumps(datos, indent=0) + "\n", encoding="ascii", newline="\n")
    print("cancion", len(datos["cancion"]), "teclas", [len(t) for t in datos["teclas"]])


if __name__ == "__main__":
    main()
