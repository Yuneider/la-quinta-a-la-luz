"""Pruebas de la carta del MAMBO y del envio de la espada. Uso: python pruebas/espada.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright

URL = (pathlib.Path(__file__).resolve().parent.parent / "index.html").as_uri()

def boot(page):
    page.goto(URL)
    page.wait_for_function("document.getElementById('intro').classList.contains('ready') || REDUCIR", timeout=10000)
    page.wait_for_timeout(300)
    page.click("#introGo")

def carta_al_inicio(page):
    boot(page)
    page.wait_for_selector("#carta.open", timeout=5000)
    primero = page.evaluate("() => ESPADA.carta.split(String.fromCharCode(10))[0]")
    assert primero in page.inner_text("#carta"), "la carta no muestra ESPADA.carta"
    txt = page.text_content("#carta")
    assert "provisional" not in txt.lower() and "lugar al que en realidad pertenece" in txt
    assert page.is_hidden("#card"), "#card debe seguir oculto"
    page.wait_for_function("document.activeElement.id === 'cartaGo'", timeout=5000)
    page.click("#cartaGo")
    page.wait_for_selector("#carta", state="hidden", timeout=5000)
    page.wait_for_function("S.visited.includes(1)", timeout=5000)

def releer_carta(page):
    boot(page)
    page.click("#cartaGo")
    page.wait_for_function("S.visited.includes(1)", timeout=5000)
    page.click("#helpBtn") if page.is_hidden("#guide") else None
    page.click("#cartaBtn")
    page.wait_for_selector("#carta:not([hidden])", timeout=5000)
    antes = page.evaluate("S.visited.slice()")
    page.click("#cartaGo")
    page.wait_for_selector("#carta", state="hidden", timeout=5000)
    assert page.evaluate("S.visited") == antes, "releer no debe cambiar S.visited"

KEYS = "[...new Set(HIDDEN_ROOMS.map(r => r.hidden))]"

def a_uv(page, n):
    """Entra a la capa UV con n evidencias encontradas y el haz sobre la espada."""
    boot(page); page.click("#cartaGo")
    page.evaluate(f"""() => {{ S.visited.push(1); S.lanternTaken = true; setUV(true);
      S.found = {KEYS}.slice(0, {n}); syncMarks(); updateHUD(); renderGuide();
      light = {{x: ESPADA.c[0], y: ESPADA.c[1]}}; requestFrame(); }}""")
    page.wait_for_timeout(150)

def lit(page): return "lit" in page.get_attribute(".mark.espada", "class").split()

def espada_oculta_antes_de_5(page):
    a_uv(page, 4)
    assert not lit(page), "la espada no debe brillar con 4"
    assert "Algo más brilla" not in page.inner_text("#guide")
    assert page.get_attribute(".mark.espada", "tabindex") == "-1" and page.get_attribute(".mark.espada", "aria-hidden") == "true"

def espada_aparece_con_5(page):
    a_uv(page, 5)
    assert "Algo más brilla en la casa" in page.inner_text("#guide")
    assert lit(page), "la espada debe brillar con 5"
    assert page.get_attribute(".mark.espada", "tabindex") == "0" and page.get_attribute(".mark.espada", "aria-hidden") is None
    page.click(".mark.espada .hit", force=True)
    page.wait_for_selector("#card:not([hidden]) #keepLooking", timeout=3000)
    assert page.evaluate("ESPADA.titulo") in page.inner_text("#card")
    page.click("#keepLooking"); page.wait_for_selector("#card", state="hidden")

def espada_no_cuenta(page):
    a_uv(page, 5)
    page.evaluate("openEspada()")
    assert page.inner_text("#cHidden") == "5/10"
    assert page.evaluate("investigacionCerrada()") is False
    page.evaluate(f"() => {{ S.found = {KEYS}; syncMarks(); updateHUD(); renderGuide(); }}")
    assert page.inner_text("#cHidden") == "10/10"
    assert "Cerrar el expediente" in page.inner_text("#guide")

def clic_abre_la_del_centro(page):
    a_uv(page, 5)
    page.evaluate("plan.dispatchEvent(new PointerEvent('pointerup', {pointerType:'touch', bubbles:true}))")
    page.wait_for_selector("#card:not([hidden]) #keepLooking", timeout=3000)
    assert page.evaluate("S.espada") is True and page.evaluate("S.found.length") == 5

def atajos(page):
    boot(page); page.click("#cartaGo")
    page.click(".proto summary"); page.click("#skipAll")
    page.wait_for_timeout(200)
    page.evaluate("() => { light = {x: ESPADA.c[0], y: ESPADA.c[1]}; requestFrame(); }")
    page.wait_for_timeout(150)
    assert lit(page)
    page.click(".mark.espada .hit", force=True)
    page.wait_for_selector("#card #keepLooking", timeout=3000)
    page.click(".proto summary"); page.click("#resetBtn")
    page.wait_for_timeout(300)
    assert page.evaluate("S.espada") is False
    assert not lit(page) and page.evaluate("getComputedStyle(document.querySelector('.mark.espada')).opacity") == "0"


DESTINO = "https://example.org/museo"

def con_enlace(page, enlace, peticiones=None):
    """Abre la ficha de la espada con ESPADA.enlace fijado; example.org se responde en local."""
    def ruta(route):
        if peticiones is not None: peticiones.append(route.request.url)
        route.fulfill(status=200, content_type="text/html", body="<title>museo</title>")
    page.route("https://example.org/**", ruta)
    a_uv(page, 5)
    page.evaluate("e => { ESPADA.enlace = e; openEspada(); }", enlace)
    page.wait_for_selector("#card:not([hidden]) #keepLooking", timeout=3000)

def enviar(page):
    """Prestar -> leer la carta -> Prestar al Museo Nacional."""
    page.click("#sendSword")
    page.wait_for_selector("#carta.open", timeout=3000)
    page.click("#cartaGo")

def sin_enlace_sin_boton(page):
    for e in ("", "javascript:alert(1)"):
        con_enlace(page, e)
        assert page.query_selector("#sendSword") is None, f"no debe haber boton con enlace {e!r}"
        assert page.query_selector("#keepLooking") is not None

def notificacion_se_lee_antes(page):
    con_enlace(page, DESTINO)
    page.click("#sendSword")
    page.wait_for_selector("#carta.open", timeout=3000)
    txt = page.inner_text("#carta")
    assert "EL PRÉSTAMO NACIONAL" in txt and "Museo Nacional de Colombia" in txt and "Prestar al Museo Nacional" in txt
    assert page.is_hidden("#envio"), "se lanzo el envio sin pulsar Enviar"
    page.click("#cartaAlt")
    page.wait_for_selector("#carta", state="hidden", timeout=2000)
    page.wait_for_timeout(300)
    assert page.is_hidden("#envio") and page.url.startswith("file:"), "Volver no debe enviar ni navegar"
    page.click("#sendSword"); page.wait_for_selector("#carta.open", timeout=3000)
    page.keyboard.press("Escape")
    page.wait_for_selector("#carta", state="hidden", timeout=2000)
    assert page.is_hidden("#envio")
    page.click("#sendSword"); page.wait_for_selector("#carta.open", timeout=3000)
    page.click("#cartaGo")
    page.wait_for_selector("#envio:not([hidden])", timeout=2000)

def carta_sin_scroll_interno(page):
    boot(page)
    page.wait_for_selector("#carta.open", timeout=5000)
    ok = page.evaluate("""() => { const h = document.querySelector('.carta-hoja'), c = document.getElementById('carta'), r = h.getBoundingClientRect();
      return !/auto|scroll/.test(getComputedStyle(h).overflowY) && r.top >= 0 && r.bottom <= innerHeight && c.scrollHeight <= c.clientHeight }""")
    assert ok, "la carta no se ve completa sin scroll a 1440x900"

def carta_movil_abre_arriba(page):
    page.set_viewport_size({"width": 375, "height": 667})
    con_enlace(page, DESTINO)
    page.click("#sendSword")
    page.wait_for_selector("#carta.open", timeout=3000)
    page.wait_for_timeout(1200)
    top, y = page.evaluate("() => [document.getElementById('cartaTitle').getBoundingClientRect().top, document.getElementById('carta').scrollTop]")
    assert y == 0 and 0 <= top < 667, f"la carta movil no abre arriba: scrollTop={y}, top del titulo={top}"

def envia_y_navega(page):
    con_enlace(page, DESTINO)
    enviar(page)
    page.wait_for_selector("#envio:not([hidden])", timeout=2000)
    assert page.evaluate("ESPADA['siguiente-museo']") in page.inner_text("#envio")
    page.wait_for_url(DESTINO, timeout=6000)

def doble_clic_una_vez(page):
    peticiones = []
    con_enlace(page, DESTINO, peticiones)
    page.click("#sendSword"); page.wait_for_selector("#carta.open", timeout=3000)
    page.evaluate("() => { const b = document.getElementById('cartaGo'); b.click(); b.click(); }")
    page.wait_for_url(DESTINO, timeout=6000)
    assert len(peticiones) == 1, f"{len(peticiones)} peticiones a example.org"

def movimiento_reducido(page):
    page.emulate_media(reduced_motion="reduce")
    con_enlace(page, DESTINO)
    enviar(page)
    page.wait_for_url(DESTINO, timeout=2000)

def volver_atras(page):
    """Chromium headless no restaura file:// desde bfcache: se simula pageshow con persisted=true en el estado atascado."""
    con_enlace(page, DESTINO)
    enviar(page)
    page.wait_for_selector("#envio.fly", timeout=4000)
    page.evaluate("dispatchEvent(new PageTransitionEvent('pageshow', {persisted: true}))")
    assert page.is_hidden("#envio") and page.get_attribute("#envio", "class") == "envio"
    page.evaluate("openEspada()")
    page.click("#sendSword")  # la navegacion en curso es inminente: sin esperar a la animacion de la carta
    page.evaluate("document.getElementById('cartaGo').click()")
    page.wait_for_selector("#envio:not([hidden])", timeout=2000)

def fases(page):
    """Capturas de las fases de la animacion (no es una prueba)."""
    con_enlace(page, DESTINO)
    page.click("#sendSword")
    for letra, ms in (("a", 700), ("b", 1000), ("c", 700)):
        page.wait_for_timeout(ms)
        page.screenshot(path=str(pathlib.Path(__file__).resolve().parent.parent / f".superpowers/sdd/2026-11-30-espada-mambo/task-4-{letra}.png"))

if __name__ == "__main__":
    fallos = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for t in (carta_al_inicio, releer_carta, espada_oculta_antes_de_5, espada_aparece_con_5, espada_no_cuenta, clic_abre_la_del_centro, atajos,
                  sin_enlace_sin_boton, notificacion_se_lee_antes, carta_sin_scroll_interno, carta_movil_abre_arriba, envia_y_navega, doble_clic_una_vez, movimiento_reducido, volver_atras):
            page = b.new_page(viewport={"width": 1440, "height": 900})
            try:
                t(page); print("PASS", t.__name__)
            except Exception as e:
                fallos += 1; print("FAIL", t.__name__, "-", (str(e).splitlines() or [repr(e)])[0])
            page.close()
        b.close()
    sys.exit(1 if fallos else 0)
