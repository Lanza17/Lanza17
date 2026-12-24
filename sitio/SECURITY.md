# Seguridad

El sitio son páginas estáticas. No tiene servidor propio, base de datos, formularios ni cookies.

Ninguna página tiene JavaScript ni otra cosa que se pueda ejecutar. En `/vivo/` la música va escrita dentro del HTML, así que no pide permisos ni se conecta a ningún lado.

### Qué está cubierto

| Riesgo | Qué lo frena | Cómo se comprueba |
| --- | --- | --- |
| Código o rastreo agregado a la página | La política `default-src 'none'` del HTML | `sitio.zarpa` intenta colarlos cada vez que compila |
| Un programa agregado a `/vivo/` | La página no se arma si aparece algo ejecutable o de afuera | `pruebas.py` intenta colar ocho cosas |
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
