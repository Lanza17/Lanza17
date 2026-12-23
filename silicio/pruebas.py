"""Ataca al lenguaje, al verificador y a la traducción matemática. Uso: python pruebas.py"""
import lzma
import random
import unittest
from pathlib import Path

import circuito
import minimo
import verificar

AQUI = Path(__file__).resolve().parent
SUMADOR = (AQUI / "sumador.zarpa").read_text("ascii")
Error = circuito.Error


def al_azar(rng, n, r):
    piezas = tuple((rng.choice("&|^>"), *rng.sample(range(i), 2)) for i in range(n, n + r))
    usadas = {w for _, a, b in piezas for w in (a, b)}
    finales = [w for w in range(n, n + r) if w not in usadas or rng.random() < .2]
    return circuito.Circuito(tuple("abcdef"[:n]), piezas, tuple((f"s{i:02}", w) for i, w in enumerate(finales)))


class Dibujo(unittest.TestCase):
    def rechaza(self, dibujo, motivo):
        with self.assertRaisesRegex(Error, motivo):
            circuito.leer(dibujo)

    def test_dibujar_y_volver_a_leer_da_el_mismo_circuito(self):
        rng = random.Random(17)
        for _ in range(400):
            c = al_azar(rng, rng.randint(2, 6), rng.randint(1, 14))
            if len({w for _, *p in c.piezas for w in p if w < len(c.entradas)}) < len(c.entradas):
                continue  # una entrada sin usar no se dibuja
            leido = circuito.leer(circuito.dibujar(c))
            self.assertEqual(leido.entradas, c.entradas)
            self.assertEqual(leido.salida(), c.salida())

    def test_un_dibujo_hecho_a_mano(self):
        c = circuito.leer("a ---+\n     |\nb --[&]-- s")
        self.assertEqual(c.salida(), {"s": 0b1000})

    def test_dibujos_rotos(self):
        self.rechaza("a ---+\n\nb --[&]-- s", "unión suelta|falta el cable")
        self.rechaza("a ---+\n     |\nb --[&]--", "cable suelto")
        self.rechaza("a ---+\n     |\nb --[?]-- s", "no conozco la pieza")
        self.rechaza("a ---+\n     |\nb --[&]-~ s", "no conozco el signo")
        self.rechaza("a --+-- s\nb --+", "cortocircuito")
        self.rechaza("a ---+   +--+\n     |   |  |\n  +-[&]--+  |\n  +---------+", ".")
        self.rechaza("a ---+\n     |\na --[&]-- s", "repetido")


class Verificador(unittest.TestCase):
    def test_todos_los_circuitos_pasan(self):
        for ruta in AQUI.glob("*.zarpa"):
            with self.subTest(ruta.stem):
                verificar.verificar(ruta)

    def test_rechaza_un_circuito_con_una_pieza_cambiada(self):
        for viejo, nuevo in (("[^]", "[|]"), ("[&]", "[|]"), ("[&]", "[>]")):
            c, afirma = verificar.abrir(SUMADOR.replace(viejo, nuevo, 1))
            self.assertIsNotNone(verificar.cumple(c, afirma[0]))

    def test_rechaza_una_cuenta_que_deja_elegir(self):
        c, _ = verificar.abrir(SUMADOR)
        with self.assertRaisesRegex(Error, "no fija"):
            verificar.unica(c, "0*c + 0*s = 0")

    def test_rechaza_cifrados_que_dan_pistas(self):
        """Cambiar cualquier pieza de la cifra, o usar un solo bit de clave para dos, deja pistas."""
        c, _ = verificar.abrir((AQUI / "cifra.zarpa").read_text("ascii"))
        self.assertTrue(verificar.secreto(c, "k"))
        for i in range(len(c.piezas)):
            for signo in "&|>":
                piezas = list(c.piezas)
                piezas[i] = (signo, *piezas[i][1:])
                self.assertFalse(verificar.secreto(circuito.Circuito(c.entradas, tuple(piezas), c.salidas), "k"))
        repetida = circuito.Circuito(("k0", "m0", "m1"), (("^", 0, 1), ("^", 0, 2)), (("c0", 3), ("c1", 4)))
        self.assertFalse(verificar.secreto(repetida, "k"))

    def test_rechaza_demostraciones_rotas(self):
        c, _ = verificar.abrir(SUMADOR)
        cl, _ = minimo.clausulas(3, [t for _, t in sorted(c.salida().items())], 4)
        lineas = lzma.decompress((AQUI / "pruebas" / "sumador-4.lrat.xz").read_bytes()).decode().splitlines()
        verificar.revisar(cl, "\n".join(lineas))
        with self.assertRaisesRegex(Error, "no termina"):
            verificar.revisar(cl, "\n".join(lineas[:-1]))
        with self.assertRaises(Error):
            verificar.revisar(cl, lineas[-1])
        # Romper cualquier paso: sacar la primera pista o inventar una cláusula vacía.
        for i in random.Random(17).sample(range(len(lineas)), 60):
            numeros = lineas[i].split()
            corte = numeros.index("0", 1)
            for roto in (numeros[:corte + 1] + numeros[corte + 2:], [numeros[0], "0", *numeros[corte + 1:]]):
                if roto != numeros and (len(numeros) - corte > 3):
                    with self.assertRaises(Error):
                        verificar.revisar(cl, "\n".join([*lineas[:i], " ".join(roto), *lineas[i + 1:]]))

    def test_no_demuestra_lo_que_es_falso(self):
        """Con 5 piezas el sumador existe: la demostración de 4 no puede servir para 5."""
        c, _ = verificar.abrir(SUMADOR)
        cl, _ = minimo.clausulas(3, [t for _, t in sorted(c.salida().items())], 5)
        with self.assertRaises(Error):
            verificar.revisar(cl, lzma.decompress((AQUI / "pruebas" / "sumador-4.lrat.xz").read_bytes()).decode())


def tamanos(hasta):
    """Por fuerza bruta: la menor cantidad de piezas para cada función de 3 bits, y para el sumador."""
    base = [0b10101010, 0b11001100, 0b11110000]
    menor, sumador = {}, None

    def seguir(cables, r):
        nonlocal sumador
        for f in cables[3:]:
            menor[f] = min(menor.get(f, 99), r)
        if r and 0b10010110 in cables and 0b11101000 in cables:
            sumador = min(sumador or 99, r)
        if r == hasta:
            return
        for k in range(len(cables)):
            for j in range(k):
                a, b = cables[j], cables[k]
                for f in (a & b, a | b, a ^ b, a & ~b, b & ~a):
                    if f and f not in cables:
                        seguir([*cables, f], r + 1)

    seguir(base, 0)
    return menor, sumador


class Matematica(unittest.TestCase):
    """La traducción a cláusulas se compara con la fuerza bruta, que no usa nada de ella."""

    def test_el_sumador_no_sale_con_cuatro(self):
        self.assertIsNone(tamanos(4)[1])

    def test_coincide_con_la_fuerza_bruta(self):
        try:
            from pysat.solvers import Solver
        except ImportError:
            self.skipTest("falta python-sat")
        menor, _ = tamanos(3)
        entradas = {0b10101010, 0b11001100, 0b11110000}
        for f in range(2, 256, 2):
            if f in entradas:
                continue
            for r in (1, 2, 3):
                with Solver("cadical195", bootstrap_with=minimo.clausulas(3, [f], r)[0]) as b:
                    # Con r piezas, todas necesarias, tiene que salir justo cuando r es el mínimo.
                    if r <= menor.get(f, 4):
                        self.assertEqual(b.solve(), r == menor.get(f, 4), (f, r))


if __name__ == "__main__":
    unittest.main()
