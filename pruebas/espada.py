"""Pruebas de la carta del MAMBO. Uso: python pruebas/espada.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright

URL = (pathlib.Path(__file__).resolve().parent.parent / "index.html").as_uri()

def boot(page):
    page.goto(URL)
    page.wait_for_function("document.getElementById('intro').classList.contains('ready')", timeout=10000)
    page.wait_for_timeout(300)
    page.click("#introGo")

def carta_al_inicio(page):
    boot(page)
    page.wait_for_selector("#carta.open", timeout=5000)
    primero = page.evaluate("() => ESPADA.carta.split(String.fromCharCode(10))[0]")
    assert primero in page.inner_text("#carta"), "la carta no muestra ESPADA.carta"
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

if __name__ == "__main__":
    fallos = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for t in (carta_al_inicio, releer_carta):
            page = b.new_page(viewport={"width": 1440, "height": 900})
            try:
                t(page); print("PASS", t.__name__)
            except Exception as e:
                fallos += 1; print("FAIL", t.__name__, "-", str(e).splitlines()[0])
            page.close()
        b.close()
    sys.exit(1 if fallos else 0)
