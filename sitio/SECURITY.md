# Seguridad

El sitio son páginas estáticas. No tiene servidor propio, base de datos, formularios ni cookies.

Solo `/vivo/` usa JavaScript. Su política de seguridad deja correr un único programa, identificado por su huella SHA-256, y no lo deja conectarse a ningún lado. Suena sin pedir permisos. Escuchar el micrófono o la compu es opcional: el permiso se pide al tocar el botón, el sonido solo se mide para dibujar y no se graba. Si elegís una canción, el archivo no sale de tu computadora.

### Qué está cubierto

| Riesgo | Qué lo frena | Cómo se comprueba |
| --- | --- | --- |
| Código o rastreo agregado a la página | La política `default-src 'none'` del HTML | `sitio.zarpa` intenta colarlos cada vez que compila |
| HTML hostil dentro de un texto | Todo texto sale escapado | `construir.py` envenena todos los campos y exige que nada pase |
| Una página distinta de su código | La construcción es reproducible | `construir.py --comprobar` |
| Un archivo cambiado | Huellas SHA-256 | `lanzar.py --comprobar` |
| Una acción de GitHub alterada | Están fijadas por commit, con permiso solo de lectura | `.github/workflows/comprobar.yml` |

### Qué no está cubierto

- Quien tenga acceso a la cuenta de GitHub puede cambiar el sitio, y también las huellas. Por eso conviene usar verificación en dos pasos.
- La política va dentro del HTML porque GitHub Pages no deja configurar encabezados. Así no puede impedir que otro sitio muestre esta página en un marco.
- GitHub registra la dirección IP de quienes visitan páginas alojadas en GitHub Pages.

### Avisar de un problema

Escribí a agus.lanza.tae@gmail.com con los pasos para reproducirlo.
