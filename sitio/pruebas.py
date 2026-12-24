"""Ataca al lenguaje: programas que Zarpa tiene que rechazar. Uso: python pruebas.py"""
import base64
import unittest

import construir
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
    """La pagina que suena promete no tener nada ejecutable. Tambien se ataca."""

    @classmethod
    def setUpClass(cls):
        cls.pagina = (construir.DESTINO / "vivo/index.html").read_text("ascii")

    def test_cumple(self):
        self.assertIsNone(suena.revisar(self.pagina))

    def test_ataques(self):
        for ataque in ("<script>1</script>", "<svg onload=1>", "<b onclick=1>", '<a href="javascript:1">', "<iframe>",
                       '<audio src="https://x.test/a.webm">', "\u00f1", " " * suena.LIMITE):
            self.assertIsNotNone(suena.revisar(self.pagina.replace("</main>", ataque + "</main>")), ataque[:30])
        self.assertIsNotNone(suena.revisar(self.pagina.replace("default-src 'none'", "default-src *")))
        self.assertIsNotNone(suena.revisar(self.pagina.replace("default-src 'none'", "default-src 'none'; script-src *")))

    def test_las_letras_que_dibujan_son_el_sonido(self):
        dibujo = self.pagina[self.pagina.index('id="cancion"'):]
        dibujo = dibujo[dibujo.index("base64,") + 7:]
        letras = "".join(dibujo[:dibujo.index('"')].split())
        self.assertEqual(letras, suena.guardado()["cancion"])
        a_la_vista = (construir.DESTINO / "vivo/letras/index.html").read_text("ascii")
        self.assertEqual("".join(a_la_vista[a_la_vista.index("<pre"):a_la_vista.index("</pre>")].partition(">")[2].split()), letras)
        self.assertTrue(base64.b64decode(letras, validate=True).startswith(b"\x1aE\xdf\xa3"))  # la firma de un archivo WebM


class Codigo(unittest.TestCase):
    def test_todo_el_codigo_es_ascii_y_no_hay_javascript(self):
        raiz = construir.RAIZ.parent
        archivos = [f for carpeta in ("sitio", "silicio", ".github/workflows") for f in (raiz / carpeta).rglob("*")
                    if f.suffix in (".py", ".css", ".html", ".zarpa", ".json", ".ps1", ".yml", ".js", ".mjs")]
        self.assertGreater(len(archivos), 20)
        for f in archivos:
            self.assertTrue(f.read_bytes().isascii(), f"{f} tiene letras que no son ASCII")
            self.assertNotIn(f.suffix, (".js", ".mjs"), f"{f} es JavaScript")
            if f.suffix == ".html":
                self.assertNotRegex(f.read_text("ascii"), r"(?i)<script|javascript:|\son\w+\s*=", f"{f} tiene JavaScript")


if __name__ == "__main__":
    unittest.main()
