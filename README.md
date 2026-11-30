# La Quinta a la luz

Recorrido interactivo por la Casa Museo Quinta de Bolívar: un plano con 14 espacios, sus alrededores, las piezas que muestra el museo y una capa oculta que aparece con la linterna UV.

## Verlo

Abre `index.html` en el navegador. No necesita instalación ni servidor.

Dos versiones públicas en GitHub Pages (las publica `.github/workflows/publicar.yml`):

- <https://yuneider.github.io/la-quinta-a-la-luz/> — rama `version-sin-integrar`, la versión congelada sin la espada.
- <https://yuneider.github.io/la-quinta-a-la-luz/museos/> — rama `main`, con la carta del MAMBO y la espada.

Un cambio en cualquiera de las dos ramas republica todo el sitio. `sincronizar.yml` solo corre en `main`: en `version-sin-integrar`, ejecuta `node scripts/sincronizar.js` en tu equipo antes de hacer commit.

## Estructura

- `index.html` — solo la estructura de la página; carga los archivos de `css/` y `js/`.
- `css/` — el aspecto, un archivo por parte:
  - `base.css` — colores y tipografías (museo y luz UV), fondo y estructura.
  - `plano.css` — el plano y lo que aparece bajo la luz UV.
  - `panel.css` — cartela, guía, contadores y botones.
  - `final.css` — pantalla final.
  - `carrusel.css` — carrusel de imágenes y fila de números para celular.
  - `responsive.css` — ajustes para celular.
  - `espada.css` — la carta del MAMBO y la animación del envío de la espada.
  - `experiencia.css` — introducción, destellos, candados y cartela en una sola vista (se carga de último).
- `js/` — el comportamiento, un archivo por parte:
  - `contenido.js` — **los textos y las imágenes**, generado desde `contenido/` con `node scripts/sincronizar.js`. No se edita a mano.
  - `datos.js` — la estructura: geometría de los espacios sobre el plano, cuáles tienen pieza y cuál evidencia oculta guarda cada uno.
  - `estado.js` — estado del recorrido y funciones de ayuda.
  - `plano.js` — dibuja el plano, la linterna, las cintas y las huellas.
  - `panel.js` — cartela de cada espacio, guía y ficha de cada hallazgo.
  - `linterna.js` — la luz UV.
  - `final.js` — pantalla final y respuesta del visitante.
  - `atajos.js` — atajos del prototipo y reinicio.
  - `espada.js` — la carta del MAMBO y la espada de Bolívar (con su envío al siguiente museo).
  - `sonido.js` — música de fondo (normal y UV) y efectos.
  - `experiencia.js` — introducción UV, «LUZ» interactivo del título, destellos y avisos.
  - `app.js` — arranque (se carga de último).
- `assets/` — archivos que la vista ya usa (el plano oficial del museo).
- `contenido/` — **la fuente de los textos e imágenes**: una carpeta por espacio y, en `contenido/uv/`, una por evidencia de la capa oculta; cada una con `imagenes/`, `sonido/` y `texto/`. Ver [contenido/README.md](contenido/README.md).
- `pruebas/` — pruebas del navegador (`espada.py`).
- `scripts/sincronizar.js` — pasa lo que hay en `contenido/` a `js/contenido.js` y crea las copias web de las imágenes.
- `optimizadas/` — copias `.webp` de las imágenes y copias livianas de la música de fondo que carga la vista. Se generan solas; no se editan a mano.

## Cómo cambiar textos e imágenes

1. Busca en [contenido/](contenido/) la carpeta del espacio (lleva el mismo número que en el plano) o, para la capa oculta, la de la evidencia en [contenido/uv/](contenido/uv/).
2. Edita los archivos de `texto/` o sube imágenes a `imagenes/`. Su `README.md` dice qué archivo es cada cosa. En GitHub: entra a la carpeta → **Add file** → **Upload files**.
3. Anota de dónde viene cada archivo y su licencia en `texto/creditos.md` de esa carpeta.
4. Listo: al llegar el cambio a `main`, una acción de GitHub (`.github/workflows/sincronizar.yml`) corre `scripts/sincronizar.js`, reescribe `js/contenido.js` y lo sube sola. La vista publicada cambia uno o dos minutos después. Si falta algún texto, el aviso queda en el resumen de la acción (pestaña **Actions**).

Para ver el cambio en tu computador antes de subirlo, corre el mismo comando (necesita [Node.js](https://nodejs.org)):

```
node scripts/sincronizar.js
```

Todas las imágenes de una carpeta salen en su carrusel en orden alfabético; la que empieza por `01_` es la portada. Las fotos se suben tal como salen de la cámara: `scripts/sincronizar.js` crea en `optimizadas/` una copia `.webp` liviana (necesita `npm install` una vez; la acción de GitHub lo hace sola). Los pies de foto se editan en [contenido/pies-de-foto/](contenido/pies-de-foto/).

La música de fondo es `contenido/general/sonido/Instrumental1.mp3` en la versión normal e `InstrumentalUV.mp3` con la luz UV (los nombres están en `MUSICA`, en `scripts/sincronizar.js`); al cambiar de modo una pista se desvanece y entra la otra. Se suben tal cual: `scripts/sincronizar.js` recomprime a 96 kb/s en `optimizadas/` la que pese más de 128 kb/s y mide su sonoridad, para que la vista iguale el volumen de las dos (necesita [ffmpeg](https://ffmpeg.org/); la acción de GitHub lo instala sola cuando cambia una pista). Nada se descarga hasta que se activa el sonido, y la pista UV solo al encender la luz UV. El volumen general está en `MUSICA_VOL`, en `js/sonido.js`. Los demás sonidos de `contenido/` todavía no se conectan a la vista.

## Reglas del recorrido

- Cada carga de la página empieza con una introducción (`js/experiencia.js`) y reinicia el recorrido: el progreso no se guarda.
- El recorrido empieza siempre en el Jardín (1): los demás espacios están cerrados hasta abrirlo (`START_ROOM`).
- Los espacios se abren solo con clic, toque o teclado (no al pasar el cursor).
- Los espacios 8, 9, 10, 11 y 12 están acordonados («investigación en curso») y se abren al encontrar todas las evidencias de la vista UV (`LOCKED_ROOMS` en `js/datos.js`).
- La linterna UV aparece siempre que se abre el Comedor (5), sin importar cuántos espacios se hayan visto (`LANTERN_ROOM`).
- Con la luz UV encendida toda la pantalla se oscurece y el haz sigue al cursor por toda ella; las huellas siguen estando en el plano.
- El sonido viene activado; empieza a sonar con el botón de la introducción, porque los navegadores no dejan reproducir audio antes de un clic.
- En la vista normal, cada 26 a 50 segundos un destello UV muestra una huella y una frase (`FRASES` en `js/experiencia.js`). Son dos destellos por evento, por debajo del umbral de 3 por segundo; con «reducir movimiento» se cambian por un aviso sin parpadeo.
- Al tocar «LUZ» en el título, un haz UV recorre la página y muestra una pista según el avance.
- El tamaño del haz UV es `R_LIGHT` en `js/datos.js`: más pequeño, más difícil encontrar las huellas.
- Tras la introducción sale la carta del MAMBO (`showCarta`); se puede releer desde la guía.
- La espada de Bolívar aparece en la capa UV al encontrar `ESPADA_AT` evidencias (`js/datos.js`) y no cuenta entre las 10.
- Su ficha ofrece «Enviar la espada a {siguiente museo}» solo si el enlace de `contenido/general/espada/texto/enlace.txt` empieza por `https://`; al pulsarlo se anima una carta que se sella y se abre ese enlace en la misma pestaña.

## Pruebas

```
pip install playwright && python -m playwright install chromium
python pruebas/espada.py
```
