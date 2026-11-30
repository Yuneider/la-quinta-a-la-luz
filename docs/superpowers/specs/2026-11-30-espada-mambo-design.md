# La espada de Bolívar: integración con otros museos

## Para qué

Varios equipos forman una cadena de museos que se pasan la espada de Bolívar por carta. A La Quinta
le llega una carta del MAMBO que cuenta cómo nos entregan la espada. La espada queda escondida en la
capa UV y, al encontrarla, el visitante puede enviarla al siguiente museo (el enlace de otro equipo)
con una animación de carta que viaja.

## Qué se construye

1. **Carta del MAMBO al inicio.** Pantalla propia que aparece después de «Encender la luz» y antes de
   abrir el Jardín: un sobre con sello de lacre del MAMBO se abre y deja leer la carta en papel de
   época. Botón «Entrar a la Quinta» → Jardín (1), como hoy. La guía ofrece «Releer la carta del MAMBO».
2. **La espada en la capa UV (enfoque A).** Es una huella más del sistema UV (mismo brillo, misma
   detección del haz, mismo clic), con su propio punto en el plano:
   - No existe hasta que el visitante encuentra **5 de las 10 evidencias**. Entonces aparece y la guía
     UV avisa: «Algo más brilla en la casa…».
   - No cuenta en el «0/10» ni en la condición de «Investigación concluida».
   - Está en un lugar por el que el visitante ya pasó la luz («siempre estuvo ahí»).
3. **Dos finales.** La ficha de la espada trae:
   - «Enviar la espada al siguiente museo»: la carta se dobla, entra al sobre, se sella con lacre, el
     sobre sale volando y la página abre el enlace del siguiente museo **en la misma pestaña**.
   - «Seguir investigando»: cierra la ficha; el recorrido sigue hasta las 10 evidencias y el expediente,
     como hoy.

4. **Dos versiones publicadas (solo cuando se apruebe la integración y se una a `main`).** La versión
   sin integrar sigue siempre disponible:
   - `https://yuneider.github.io/la-quinta-a-la-luz/` → versión sin integrar (rama nueva
     `version-sin-integrar`, creada desde la etiqueta `v2.0`; admite arreglos sin la espada).
   - `https://yuneider.github.io/la-quinta-a-la-luz/museos/` → versión con la carta y la espada (`main`).
   - Un flujo nuevo de GitHub Actions arma el sitio con las dos ramas y lo publica; Pages pasa de
     «desplegar desde la rama» a «GitHub Actions». Se ejecuta al subir a cualquiera de las dos ramas y
     también al terminar «Sincronizar contenido» (los commits del bot no disparan otros flujos).
   - Hasta la aprobación, Pages sigue igual que hoy y la integración vive solo en `integracion-museos`.

## Contenido

Nueva carpeta `contenido/general/espada/`, sincronizada a `js/contenido.js` por
`scripts/sincronizar.js` como el resto:

- `texto/carta.txt` (carta del MAMBO), `texto/remitente.txt` (firma)
- `texto/titulo.txt` y `texto/descripcion.txt` (ficha de la espada)
- `texto/siguiente-museo.txt` (nombre) y `texto/enlace.txt` (URL del siguiente equipo)
- `imagenes/` (foto o ilustración de la espada, opcional)

Mientras el grupo los envía, van **textos provisionales** marcados como tales; si falta el enlace,
el botón de enviar no aparece.

## No se hace

- No se guarda el progreso (sigue empezando de cero en cada carga).
- No se cambian las 10 evidencias, los espacios acordonados ni el expediente final.
- No se recibe ni valida nada del otro equipo: solo se enlaza.

## Enfoques considerados

- **A (elegido):** la espada reutiliza el sistema de huellas UV con un punto propio. Poco código
  nuevo, misma sensación que las demás huellas.
- B: objeto aparte con su propia lógica de luz. Más libertad visual, pero duplica la detección del
  haz. Descartado.
- Carta dentro de la introducción en vez de pantalla propia: sobrecarga la intro. Descartado.

## Decisiones del constructor (propuestas, se pueden corregir)

- Punto de la espada: en el camino de la entrada (punto `[484,660]` del plano), por donde empieza la
  luz UV: siempre estuvo ahí. La Alcoba del Libertador (7) es muy pequeña y la espada quedaba encima
  de la huella 2.
- Respeta «reducir movimiento»: sin vuelo del sobre, transición suave y luego el enlace.
- Constantes nuevas en `js/datos.js`: `ESPADA_AT = 5` y la posición de la espada.
- Actualizar el README (reglas del recorrido, contenido y las dos direcciones publicadas).
- La raíz del sitio queda con la versión sin integrar para que no cambie el enlace del reporte ni el
  que ya se compartió; la integrada va en `/museos/`.
