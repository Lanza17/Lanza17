# LANZA17

**[Ver el sitio](https://lanza17.github.io/Lanza17/)**

Sitio personal de Agustín Lanza. Un leopardo de las nieves hecho de texto, HTML y CSS, sin JavaScript en ninguna página. En [`/vivo/`](https://lanza17.github.io/Lanza17/vivo/) el mismo leopardo suena y responde al mouse.

*[Read this in English](#english)*

```text
+-[ POR PÁGINA ]-----------+
|                          |
| ARCHIVOS    1            |
| JAVASCRIPT  0            |
| COMPRIMIDA  17 KB        |
|                          |
+--------------------------+
```

### I · Cómo se arma

```bash
python -m pip install -r requirements.txt
python construir.py   # arma docs/ y escribe en la página su propio peso
python tarjeta.py     # imagen para compartir en redes, necesita Chrome o Edge
python lanzar.py      # escribe RELEASE.nfo y SHA256SUMS
```

### II · Zarpa, el lenguaje del sitio

`sitio.zarpa` tiene los textos, lo que la página promete y cómo atacarlo. Es ASCII puro.

```text
afirma nativa el codigo fuente es ASCII puro
  exige-ascii
ataca nativa cambia "&#241;" por "\~n"
```

- Una promesa sin ataque **no compila**.
- Un ataque que no rompe su promesa **tampoco**: esa promesa no prueba nada.
- Todo texto sale escapado. El compilador llena cada campo con HTML hostil y exige que nada pase.

```bash
python construir.py --comprobar   # compila, ataca y compara con docs/ byte por byte
python pruebas.py                 # programas malos que el lenguaje tiene que rechazar
python lanzar.py --comprobar      # ningún archivo cambió
```

GitHub Actions corre lo mismo en Linux y en Windows. La versión de referencia es Python 3.13: otra puede comprimir distinto y cambiar una cifra.

### III · Dónde está cada cosa

| Archivo | Para qué |
| --- | --- |
| `sitio.zarpa` | Los textos, las promesas y los ataques |
| `zarpa.py` | El lenguaje |
| `estilo.css` | El diseño |
| `construir.py` | La estructura de la página |
| `capas.py` | Convierte los retratos en texto corrido, un byte por carácter |
| `suena.py`, `suena.css` | El leopardo que suena, en `/vivo/`, solo con HTML y CSS |
| `tocar.py`, `suena.json` | Hace la música con el circuito `contador` y la guarda como letras. Solo hace falta para cambiarla: necesita ffmpeg |
| `kilo.py` | Arma la versión del sitio que entra en 1 KB |
| `pelaje.py` y `chip.py` | Generan las texturas ASCII del fondo |
| `vivo.py` | Hace funcionar en la página los circuitos de [`silicio/`](../silicio), solo con CSS |
| `docs/` | El sitio listo para publicar |

### IV · Decisiones

- **Todo el estilo va dentro del HTML.** La página se ve completa con un solo pedido.
- **El retrato es texto.** Se mueve con CSS, también con JavaScript y SVG desactivados.
- **La lente sigue al mouse solo con CSS.** Una grilla invisible detecta la posición con `:hover` y `:has()`. La lente y el chip se mueven en sentidos opuestos, así nada se redibuja.
- **En reposo no gasta.** Las animaciones terminan solas y el leopardo se duerme. Se despierta con el mouse.
- **El código fuente es ASCII puro**, también el de los programas que arman el sitio. Una prueba falla si aparece otra letra. Las tildes van como entidades HTML, y el leopardo aparece al abrir el código.
- **La música son letras.** En `/vivo/` el sonido va escrito en el HTML, y esas letras están acomodadas para dibujar al leopardo. El dibujo sigue a la música con `:playing`, que en CSS dice si un audio está sonando. Sin JavaScript no se puede escuchar un micrófono ni usar otra canción.
- **La animación se puede pausar** y queda quieta si tu sistema pide menos movimiento.

- **Hay una frase que el HTML no contiene.** La calcula un circuito mientras se muestra. Tiene un costo: un lector de pantalla y un buscador tampoco la leen. Por eso el resto del texto sigue siendo texto.

### V · Publicarlo

GitHub Pages sirve la rama `gh-pages`, que es una copia de `docs/`. Desde la raíz del repositorio:

```bash
git subtree push --prefix sitio/docs origin gh-pages
```

Si usás otro dominio, cambiá `SITIO` en `construir.py` y volvé a armarlo.

### VI · Volver atrás

```powershell
.\Volver.ps1 -WhatIf                      # muestra qué haría, sin cambiar nada
.\Volver.ps1 -Version v1.0.0 -Publicar    # vuelve a esa versión y la sube
```

Guarda un respaldo antes de empezar y no borra historia.

### English

Agustín Lanza's personal site: a snow leopard made of text, HTML and CSS, with no JavaScript on any page. At [`/en/vivo/`](https://lanza17.github.io/Lanza17/en/vivo/) the leopard plays music: the sound is written in the HTML as letters, and those letters draw the leopard. Run `python construir.py` to build it into `docs/`. The site is written in Zarpa, a small language where a promise without an attack that breaks it does not compile.

### Licencia

[MIT](LICENSE).
