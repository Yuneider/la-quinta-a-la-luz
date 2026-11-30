# La espada de Bolívar (cadena de museos) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Carta del MAMBO al inicio, la espada de Bolívar como hallazgo UV extra a partir de 5 evidencias, envío animado al siguiente museo y, tras la aprobación, las dos versiones publicadas en GitHub Pages.

**Architecture:** Página estática sin librerías (HTML/CSS/JS sueltos, globales compartidos, orden de `<script>` en `index.html`). El contenido nuevo sale de `contenido/general/espada/` y llega por `js/contenido.js` vía `scripts/sincronizar.js`. Lo nuevo vive en `js/espada.js` y `css/espada.css`, y engancha en los puntos existentes (intro, huellas UV, guía).

**Tech Stack:** HTML/CSS/JS del navegador, Node (`scripts/sincronizar.js`), pruebas de extremo a extremo con Python + Playwright (`pip install playwright && python -m playwright install chromium`).

**Spec:** `docs/superpowers/specs/2026-11-30-espada-mambo-design.md`

## Global Constraints

- Ponytail full: el cambio más pequeño que resuelva todo; sin librerías nuevas en la página.
- Textos de la interfaz en español, con el tono de los existentes.
- `ESPADA_AT = 5`: la espada existe solo con `S.found.length >= 5`.
- La espada no cuenta en `HIDDEN_ROOMS`, en el «x/10» ni en `investigacionCerrada()`.
- El enlace del siguiente museo se abre en la **misma pestaña** y solo si empieza por `https://`; si no hay enlace válido, no aparece el botón de enviar.
- Respetar `REDUCIR` (prefers-reduced-motion): sin vuelo del sobre; transición suave y luego el enlace.
- No se guarda el progreso; no cambian las 10 evidencias, los espacios acordonados ni el expediente.
- `js/contenido.js` y `optimizadas/` se generan con `node scripts/sincronizar.js`; no se editan a mano.
- Después de cambiar `js/` o `css/`, correr `node scripts/sincronizar.js` (reescribe las versiones `?v=` de `index.html`).
- Commits en la rama `integracion-museos`, mensaje terminado en `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

- Espada y huella cercanas bajo el haz: el clic/toque debe abrir la que está en el centro, nunca ambas → prueba en Task 3.
- Visitante que encuentra la espada y luego sigue: el contador sigue en x/10 y el expediente se cierra igual con 10 → prueba en Task 3.
- `enlace.txt` vacío o con algo que no es `https://` (p. ej. `javascript:`): no hay botón de enviar → prueba en Task 4.
- Doble clic en «Enviar»: una sola animación y una sola navegación → prueba en Task 4.
- Atajo «Revelar todas las evidencias» y «Reiniciar»: la espada aparece con el primero y desaparece con el segundo → prueba en Task 3.

---

### Task 1: Contenido de la espada y sincronización

**Files:**
- Create: `contenido/general/espada/texto/{carta,remitente,titulo,descripcion,siguiente-museo,enlace}.txt`, `contenido/general/espada/imagenes/.gitkeep`, `contenido/general/espada/README.md`
- Modify: `scripts/sincronizar.js` (bloque `datos` ~línea 191 y avisos ~línea 225), `js/datos.js` (al final)

**Interfaces:**
- Produces: `CONTENIDO.espada = {carta, remitente, titulo, descripcion, "siguiente-museo", enlace, imgs:[]}` y en `js/datos.js` `const ESPADA = Object.assign({c:[484,660]}, CONTENIDO.espada || {imgs:[]})` y `const ESPADA_AT = 5`.

- [ ] **Step 1:** Crear los textos provisionales. Cada uno empieza con `[PROVISIONAL]` salvo `enlace.txt`, que queda **vacío**. La carta (3 párrafos, primera persona del MAMBO, firmada en `remitente.txt`) cuenta que el MAMBO envía la espada a la Quinta y que quedó escondida en la casa, visible solo con luz UV. `README.md` explica cada archivo como los README de las demás carpetas.
- [ ] **Step 2:** En `sincronizar.js` agregar `espada: await una(path.join(CONTENIDO, "general", "espada"), ["carta","remitente","titulo","descripcion","siguiente-museo","enlace"])` a `datos`, y un aviso si falta `carta`, `titulo` o `enlace` (mismo estilo que `revisar`).
- [ ] **Step 3:** Agregar `ESPADA` y `ESPADA_AT` a `js/datos.js` con un comentario de una línea: la espada está en la entrada, «siempre estuvo ahí».
- [ ] **Step 4:** Run: `node scripts/sincronizar.js` → Expected: termina sin error, avisa que falta `enlace`, y `grep -c '"espada"' js/contenido.js` da `1`.
- [ ] **Step 5:** Commit `Add sword content folder and sync it to contenido.js`.

### Task 2: Carta del MAMBO al inicio

**Files:**
- Create: `js/espada.js`, `css/espada.css`, `pruebas/espada.py`
- Modify: `index.html` (sección `#carta` después de `#intro`; `<link>` de `css/espada.css` después de `experiencia.css`; `<script>` de `js/espada.js` antes de `app.js`), `js/experiencia.js:68-78` (el clic de `#introGo`), `js/panel.js` (guía normal, línea ~205)

**Interfaces:**
- Consumes: `ESPADA` (Task 1), `openRoom`, `START_ROOM`, `flashLuz`, `scheduleScare`.
- Produces: `showCarta(onClose?: () => void): void` y `#carta` con botón `#cartaGo`; guía con botón `#cartaBtn`.

- [ ] **Step 1: Prueba que falla.** `pruebas/espada.py` (Playwright, abre `index.html` como `file://`, viewport 1440×900, función `boot(page)` que espera la intro y hace clic en `#introGo`). Prueba `carta_al_inicio`: tras `#introGo`, `#carta` está visible, su texto contiene `ESPADA.carta` y `#card` sigue oculto; clic en `#cartaGo` → `#carta` oculto y `S.visited` incluye `1`. Prueba `releer_carta`: con la carta cerrada, clic en `#cartaBtn` → `#carta` visible; `#cartaGo` la cierra sin cambiar `S.visited`.
- [ ] **Step 2:** Run: `python pruebas/espada.py` → Expected: FAIL (`#carta` no existe).
- [ ] **Step 3:** Implementar. `#introGo` ya no abre el Jardín: llama `showCarta(() => { openRoom(START_ROOM); flashLuz(); scheduleScare(...) })` con los mismos tiempos de hoy. `showCarta` pinta la carta (párrafos de `ESPADA.carta`, firma `ESPADA.remitente`), anima el sobre con lacre «MAMBO» que se abre y muestra el papel (CSS; con `REDUCIR` aparece directo), enfoca `#cartaGo` («Entrar a la Quinta» la primera vez, «Volver a la casa» al releer) y cierra con Escape. `role="dialog"`, `aria-modal`, `aria-labelledby`. Los destellos (`scare`) no se disparan con la carta abierta.
- [ ] **Step 4:** Run: `node scripts/sincronizar.js && python pruebas/espada.py` → Expected: PASS.
- [ ] **Step 5:** Commit `Show the MAMBO letter after the intro`.

### Task 3: La espada en la capa UV

**Files:**
- Modify: `js/estado.js` (`nuevoEstado`: `espada:false`), `js/plano.js` (`drawMarks`, `syncMarks`), `js/linterna.js` (`paint` y `pointerup`), `js/panel.js` (`renderGuide` modo UV y `openHidden`), `js/atajos.js` (nada si `reset` ya usa `nuevoEstado`), `js/espada.js`, `css/espada.css`, `pruebas/espada.py`

**Interfaces:**
- Consumes: `ESPADA`, `ESPADA_AT` (Task 1).
- Produces: `espadaVisible(): boolean` (= `S.found.length >= ESPADA_AT`), marca SVG `.mark.espada` con `data-h="espada"`, `openEspada(): void` (marca `S.espada = true`, abre la ficha con `#sendSword` y `#keepLooking`).

- [ ] **Step 1: Pruebas que fallan** en `pruebas/espada.py`:
  - `espada_oculta_antes_de_5`: con 4 evidencias (`S.found` = 4 claves + `syncMarks()`), luz UV y el haz en `ESPADA.c` → `.mark.espada` no tiene clase `lit`.
  - `espada_aparece_con_5`: con 5 → la guía UV contiene «Algo más brilla en la casa»; haz en `ESPADA.c` → `lit`; clic → `#card` contiene `ESPADA.titulo` y `#keepLooking`.
  - `espada_no_cuenta`: tras abrir la espada, el HUD sigue mostrando `5/10` y `investigacionCerrada()` es `false`; con las 10 sale «Cerrar el expediente» como hoy.
  - `clic_abre_la_del_centro`: haz en `ESPADA.c` con toque (`pointerType` touch) → se abre la espada, no una evidencia.
  - `atajos`: «Revelar todas» → `.mark.espada` existe y se puede abrir; «Reiniciar» → `S.espada === false` y la espada deja de verse.
- [ ] **Step 2:** Run: `python pruebas/espada.py` → Expected: FAIL.
- [ ] **Step 3:** Implementar. En `drawMarks` se agrega una marca más con la forma de las huellas pero con silueta de espada (path SVG simple) y sin número. En `paint` su opacidad se calcula igual pero vale `0` si `!espadaVisible()`. En `pointerup` táctil entra en la búsqueda del más cercano con la misma regla. Con `S.espada` se ve marcada con tiza como las encontradas. En `renderGuide` UV, si `espadaVisible() && !S.espada`, una línea: «Algo más brilla en la casa… algo que siempre estuvo ahí.» Al llegar a 5 en `openHidden`: `toast` con ese texto. La ficha de la espada: título, descripción, imagen si hay (`gallery`), «Enviar la espada a {siguiente-museo}» (`#sendSword`, Task 4) y «Seguir investigando» (`#keepLooking` → `closeCard`).
- [ ] **Step 4:** Run: `node scripts/sincronizar.js && python pruebas/espada.py` → Expected: PASS.
- [ ] **Step 5:** Commit `Hide Bolívar's sword in the UV layer after five evidences`.

### Task 4: Envío de la espada al siguiente museo

**Files:**
- Modify: `js/espada.js`, `css/espada.css`, `index.html` (contenedor `#envio`), `pruebas/espada.py`

**Interfaces:**
- Consumes: `ESPADA.enlace`, `ESPADA["siguiente-museo"]`, `openEspada` (Task 3).
- Produces: `enlaceValido(): string` (el enlace si empieza por `https://`, si no `""`), `enviarEspada(): void`.

- [ ] **Step 1: Pruebas que fallan:**
  - `sin_enlace_sin_boton`: con `ESPADA.enlace = ""` y con `"javascript:alert(1)"` → la ficha no tiene `#sendSword` y sí `#keepLooking`.
  - `envia_y_navega`: con `ESPADA.enlace = "https://example.org/museo"` (y `page.route` que responde 200 para no salir a internet) → clic en `#sendSword` → `#envio` visible → antes de 6 s la página está en `https://example.org/museo`.
  - `doble_clic_una_vez`: dos clics seguidos en `#sendSword` → una sola petición a `example.org`.
  - `movimiento_reducido`: con `reduced_motion="reduce"` también navega, antes de 2 s.
- [ ] **Step 2:** Run: `python pruebas/espada.py` → Expected: FAIL.
- [ ] **Step 3:** Implementar `enviarEspada`: si ya se está enviando, no hace nada. Pantalla `#envio` a oscuras: la carta (con una línea «De: La Quinta de Bolívar · Para: {siguiente-museo}») se dobla, entra al sobre, cae el sello de lacre, el sobre sale volando hacia arriba a la derecha (unos 3 s en total, solo CSS con clases por fase) y luego `location.assign(enlaceValido())`. Con `REDUCIR`: un fundido de 600 ms y navega. Sonido: reutilizar `buzzSound`/`unlockSound`.
- [ ] **Step 4:** Run: `node scripts/sincronizar.js && python pruebas/espada.py` → Expected: PASS.
- [ ] **Step 5:** Actualizar `README.md` (reglas del recorrido: carta al inicio, espada con `ESPADA_AT`, enlace en `contenido/general/espada/texto/enlace.txt`; estructura: `js/espada.js`, `css/espada.css`, `pruebas/`). Commit `Send the sword to the next museum with a letter animation`.

### Task 5 (solo tras aprobar la integración): las dos versiones en GitHub Pages

> No ejecutar hasta que el dueño apruebe la integración y pida unirla a `main`.

**Files:**
- Create: `.github/workflows/publicar.yml`
- Modify: `README.md` (sección «Verlo» con las dos direcciones)

- [ ] **Step 1:** Crear la rama `version-sin-integrar` desde la etiqueta `v2.0`, subirla y comprobar con `git rev-parse version-sin-integrar` = `0cd295e…`.
- [ ] **Step 2:** `publicar.yml`: se dispara con `push` a `main` o `version-sin-integrar`, `workflow_run` de «Sincronizar contenido» (completado) y `workflow_dispatch`. Hace checkout de `version-sin-integrar` en `_site/` y de `main` en `_site/museos/`, borra `.git`, `node_modules`, `contenido/` y `docs/` de ambas (la página solo carga `index.html`, `css/`, `js/`, `assets/`, `optimizadas/` y el manifiesto: comprobar que no se lee nada de `contenido/` antes de borrarlo), y publica con `actions/upload-pages-artifact` + `actions/deploy-pages` (permisos `pages: write`, `id-token: write`). Copiar `sincronizar.yml` a la rama `version-sin-integrar` sin cambios para que siga sincronizándose sola.
- [ ] **Step 3:** Unir `integracion-museos` a `main`, cambiar Pages a GitHub Actions (`gh api -X PUT repos/Yuneider/la-quinta-a-la-luz/pages -f build_type=workflow`) y esperar el despliegue.
- [ ] **Step 4:** Verificar: `curl -s https://yuneider.github.io/la-quinta-a-la-luz/ | grep -c 'id="carta"'` → `0`; `curl -s https://yuneider.github.io/la-quinta-a-la-luz/museos/ | grep -c 'id="carta"'` → `1`; y que el manifiesto y la música cargan en ambas (rutas relativas).
- [ ] **Step 5:** Commit del README; borrar la rama `integracion-museos` local y remota (`git push origin --delete integracion-museos`).
