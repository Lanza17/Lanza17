# Cambios

## 1.9.0, 2026-12-26

- `/manchas/` y `/en/manchas/`: escribís un nombre y sale un leopardo con manchas y melodía propias. Se baja en SVG para ponerlo en un README. El mismo nombre da siempre el mismo leopardo.
- Usa JavaScript, porque el dibujo se calcula a partir de lo que se escribe. No se conecta a ningún lado.
- Otro chip que se puede tocar: cuenta cuántos de cuatro bits están prendidos, con 9 piezas. Con 8 no se puede, y la demostración está en `silicio/`.
- Las demostraciones usan reglas nuevas para descartar circuitos repetidos. La del sumador baja de 522 a 180 pasos.

## 1.8.0, 2026-12-25

- La portada lleva a un índice de proyectos: Leopardo, Leopardo vivo, Silicio, Zarpa y Meta Racing. Cada uno tiene su hoja, con ficha técnica y enlace al código.
- El leopardo de la portada lleva cotas, como un plano: 79 columnas por 60 filas.
- Los tres circuitos comparten un panel y se abre uno por vez. El enlace a la palabra cifrada sigue funcionando.
- Nueva hoja para el leopardo que suena, con la partitura que calcula su chip.
- Una página propia para las direcciones que no existen.
- Corregido: el programa que arma la imagen para compartir en redes no arrancaba desde la 1.3.0.
- La página pasa de 17 a 19 KB comprimida. Sigue en un solo archivo y sin JavaScript.

## 1.7.0, 2026-12-24

- Vuelve el leopardo que se mueve como agua y hace música con el mouse, en `/vivo/`, tal como era en la 1.5.0. Es la única página con JavaScript.
- Se saca la versión sin JavaScript de la 1.6.0, junto con `/vivo/letras/`. El código de los programas sigue siendo ASCII puro.

## 1.6.0, 2026-12-24

- Ninguna página usa JavaScript. El leopardo que suena, en `/vivo/`, está hecho de nuevo solo con HTML y CSS: sigue al mouse, tiene seis teclas y toca la canción del circuito.
- El sonido va escrito como letras dentro del código, y esas letras dibujan al leopardo. Se ven en `/vivo/letras/`.
- Ya no escucha el micrófono ni la compu, y no se puede elegir otra canción: sin JavaScript no es posible.
- Los programas que arman el sitio también son ASCII puro, y una prueba lo comprueba.

## 1.5.0, 2026-12-23

- `/vivo/` y `/en/vivo/`: un leopardo de texto que se mueve como agua con el mouse, sigue con los ojos y suena. La melodía la calcula el circuito de `silicio/contador.zarpa`.
- Opcional: con un botón puede escuchar el micrófono o el sonido de la compu. Recién ahí pide permiso. No graba y nada sale de la computadora.
- Es la única página con JavaScript. No usa bibliotecas y no se puede conectar a ningún lado. Las demás siguen sin JavaScript.

## 1.4.0, 2026-12-23

- Una versión del sitio que entra en 1 KB: `/1k/` y `/en/1k/`. Si pasa de 1.024 bytes, el sitio no compila.
- Corregido: en pantallas de 320 px el menú se cortaba, y el enlace al código del leopardo llevaba a otro archivo.

## 1.3.0, 2026-12-23

- La página baja de 185 a 69 KB, y de 29 a 17 KB comprimida.
- El texto de los retratos se guarda una sola vez, un byte por carácter. El brillo lo calcula el navegador con una copia borrosa del mismo texto.
- La respiración es una sola sombra en movimiento, y las animaciones de los retratos comparten el mismo ritmo.

## 1.2.0, 2026-12-23

- Una palabra cifrada con una libreta de un solo uso. La clave no está en la página: se marca a mano y descifra solo con CSS.

## 1.1.0, 2026-12-23

- Un sumador dibujado en ASCII que funciona en la página, con la demostración de que no se puede hacer con menos piezas.
- Una frase que se ve y que el HTML no contiene: la calcula un circuito, solo con CSS.
- Ojos verdes y un fondo mucho más tenue.

## 1.0.0, 2026-12-23

- Página en español y en inglés, en un solo archivo cada una y sin JavaScript.
- Leopardo y sello animados con texto y CSS. El original en GIF pesaba 1.209 KB y el de la página pesa 45 KB.
- Pelaje de fondo y, debajo, un chip en ASCII que se ve por una lente que sigue al mouse.
- Las animaciones solo mueven capas o cambian su opacidad, y terminan solas. En reposo la página no dibuja nada.
- Zarpa: el lenguaje en el que está escrito el sitio. Una promesa sin un ataque que la rompa no compila.
- Código fuente en ASCII puro.
- Construcción reproducible, huellas SHA-256 y vuelta atrás con `Volver.ps1`.
