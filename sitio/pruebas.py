"""Ataca al lenguaje: programas que Zarpa tiene que rechazar. Uso: python pruebas.py"""
import json
import shutil
import subprocess
import unittest

import construir
import manchas
import suena
import zarpa

BUENO = r"""
pagina es
  titulo: Dise\~no
  lista:
    - uno | dos
afirma nativa es ASCII
  exige-ascii
ataca nativa cambia "<p>" por "\~n"
"""


def compilar(programa, pagina=b"<p>hola</p>"):
    _, afirmaciones, ataques = zarpa.leer(programa)
    zarpa.atacar(afirmaciones, ataques, {"p.html": pagina})


class Lenguaje(unittest.TestCase):
    def rechaza(self, programa, motivo, **extra):
        with self.assertRaisesRegex(zarpa.Error, motivo):
            compilar(programa, **extra)

    def test_un_programa_correcto_compila(self):
        compilar(BUENO)
        self.assertEqual(zarpa.leer(BUENO)[0]["es"], {"titulo": "Dise\u00f1o", "lista": [("uno", "dos")]})

    def test_promesa_sin_ataque(self):
        self.rechaza(BUENO[:BUENO.index("ataca")], "nadie ataca")

    def test_ataque_que_no_rompe_nada(self):
        self.rechaza(BUENO.replace(r'por "\~n"', 'por "<b>"'), "no rompe nativa")

    def test_ataque_a_algo_que_no_esta(self):
        self.rechaza(BUENO.replace('cambia "<p>"', 'cambia "<h9>"'), "no encontre")

    def test_ataque_a_una_promesa_inexistente(self):
        self.rechaza(BUENO + 'ataca otra cambia "a" por "b"', "nadie afirma")

    def test_pagina_que_no_cumple(self):
        self.rechaza(BUENO, "no cumple nativa", pagina="<p>\u00f1</p>".encode())

    def test_promesa_vacia(self):
        self.rechaza(BUENO.replace("  exige-ascii\n", ""), "ninguna regla")

    def test_caracter_fuera_de_ascii(self):
        self.rechaza(BUENO.replace("uno", "\u00f1"), "linea 5: hay un caracter fuera de ASCII")

    def test_ordenes_y_reglas_desconocidas(self):
        self.rechaza(BUENO + "borra todo", "no conozco la orden borra")
        self.rechaza(BUENO.replace("exige-ascii", "exige-magia"), "no conozco la regla")
        self.rechaza(BUENO.replace(r"\~n" + "o", r"\qo"), "no conozco la letra")

    def test_paginas_con_claves_distintas(self):
        self.rechaza(BUENO + "pagina en\n  titulo: a\n", "mismas claves: lista")

    def test_el_html_en_un_texto_sale_escapado(self):
        paginas, _, _ = zarpa.leer("pagina es\n  a: <script>1</script>\n")
        self.assertEqual(paginas["es"]["a"], "&lt;script&gt;1&lt;/script&gt;")


class Sitio(unittest.TestCase):
    def test_texto_hostil_en_todos_los_campos(self):
        construir.armar(veneno=True)

    def test_la_prueba_de_veneno_detecta_un_texto_sin_escapar(self):
        original = zarpa.envenenar
        zarpa.envenenar = lambda p: dict(p, intro=zarpa.VENENO)
        try:
            with self.assertRaisesRegex(zarpa.Error, "llega como HTML"):
                construir.armar(veneno=True)
        finally:
            zarpa.envenenar = original


class Sonora(unittest.TestCase):
    """La pagina que suena usa JavaScript. Tambien tiene promesas, y tambien se atacan."""

    @classmethod
    def setUpClass(cls):
        cls.pagina = (construir.DESTINO / "vivo/index.html").read_text("ascii")

    def test_cumple(self):
        self.assertIsNone(suena.revisar(self.pagina))

    def test_ataques(self):
        for ataque in ("new MediaRecorder(flujo)", "new RTCPeerConnection()", "fetch('https://x.test')", "eval('1')"):
            self.assertIsNotNone(suena.revisar(self.pagina.replace("</script>", ataque + "</script>")), ataque)
        self.assertIsNotNone(suena.revisar(self.pagina.replace("default-src 'none'", "default-src *")))
        self.assertIsNotNone(suena.revisar(self.pagina + " " * suena.LIMITE))

    def test_la_huella_es_la_del_programa(self):
        programa = self.pagina[self.pagina.index("<script>") + 8:self.pagina.index("</script>")]
        self.assertIn(f"script-src {suena.huella(programa)};", self.pagina)


class Manchas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pagina = (construir.DESTINO / "manchas/index.html").read_text("ascii")
        cls.programa = cls.pagina[cls.pagina.index("<script>") + 8:cls.pagina.index("</script>")]

    def test_cumple_y_su_huella_es_la_del_programa(self):
        self.assertIsNone(manchas.revisar(self.pagina))
        self.assertIn(f"script-src {suena.huella(self.programa)};", self.pagina)

    def test_ataques(self):
        self.assertIsNotNone(manchas.revisar(self.pagina + "fetch('https://x.test')"))
        self.assertIsNotNone(manchas.revisar(self.pagina + " " * manchas.LIMITE))

    @unittest.skipUnless(shutil.which("node"), "hace falta Node para correr el programa")
    def test_mismo_nombre_mismo_leopardo_y_nada_hostil_adentro(self):
        dibujo = self.programa[:self.programa.index("const $ =")]
        self.assertNotRegex(dibujo.split("\n", 1)[1], r"Math\.(sin|cos|exp|pow|random|atan2|hypot)|\*\*")
        prueba = """;const n = Array.from({length: 300}, (_, i) => "nombre" + i);
        console.log(JSON.stringify({repite: dibujar("Lanza17") === dibujar("Lanza17"), mayusculas: pelar("LANZA17").join() === pelar("lanza17").join(),
        distintos: new Set(n.map(x => pelar(x).join())).size, notas: n.every(x => melodia(x).length === 16 && melodia(x).every(v => v >= 0 && v <= 5)),
        hostil: limpiar('@a"><script>\\n&#x'), largo: limpiar("a".repeat(99)).length, ascii: /^[\\x20-\\x7e]+$/.test(dibujar("a-1"))}))"""
        r = json.loads(subprocess.run(["node", "-"], input=dibujo + prueba, capture_output=True, text=True, check=True).stdout)
        self.assertEqual(r, dict(repite=True, mayusculas=True, distintos=300, notas=True, hostil="ascriptx", largo=39, ascii=True))


    @unittest.skipUnless(shutil.which("node"), "hace falta Node para correr el programa")
    def test_los_ejemplos_de_la_portada_salen_del_programa(self):
        self.assertEqual((construir.RAIZ / "manchas.txt").read_text("ascii"), manchas.calcular())


class Codigo(unittest.TestCase):
    def test_todo_el_codigo_es_ascii_y_solo_dos_paginas_usan_javascript(self):
        raiz = construir.RAIZ.parent
        archivos = [f for carpeta in ("sitio", "silicio", ".github/workflows") for f in (raiz / carpeta).rglob("*")
                    if f.suffix in (".py", ".css", ".html", ".zarpa", ".json", ".ps1", ".yml", ".js", ".mjs")]
        self.assertGreater(len(archivos), 20)
        for f in archivos:
            self.assertTrue(f.read_bytes().isascii(), f"{f} tiene letras que no son ASCII")
            if f.suffix == ".html" and f.parent.name not in ("vivo", "manchas"):
                self.assertNotRegex(f.read_text("ascii"), r"(?i)<script|javascript:|\son\w+\s*=", f"{f} tiene JavaScript")
        self.assertEqual(sorted(f.name for f in archivos if f.suffix in (".js", ".mjs")), ["manchas.js", "suena.js"])


if __name__ == "__main__":
    unittest.main()
