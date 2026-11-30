"""Pruebas de los avisos (toast) modales. Uso: python pruebas/avisos.py"""
import pathlib, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from espada import boot

def avisar(page, msg="hola"):
    boot(page); page.click("#cartaGo")
    page.evaluate("m => toast(m)", msg)

def visible_con_foco(page):
    avisar(page)
    page.wait_for_selector("#toast:not([hidden])", timeout=2000)
    assert "hola" in page.inner_text("#toast")
    assert page.get_attribute("#toastBox", "role") == "alertdialog"
    page.wait_for_function("document.activeElement.id === 'toastGo'", timeout=2000)
    assert page.inner_text("#toastGo") == "Entendido"

def no_se_cierra_solo(page):
    avisar(page)
    page.wait_for_timeout(5000)
    assert page.is_visible("#toast"), "el aviso se cerro solo"

def boton_cierra(page):
    avisar(page)
    page.click("#toastGo")
    page.wait_for_selector("#toast", state="hidden", timeout=2000)

def escape_no_cierra_ficha(page):
    avisar(page)
    page.evaluate("openCard('<h2>Ficha</h2><button id=\"fx\">x</button>')")
    page.evaluate("toast('otro')")
    assert "otro" in page.inner_text("#toast") and "hola" not in page.inner_text("#toast")
    page.keyboard.press("Escape")
    page.wait_for_selector("#toast", state="hidden", timeout=2000)
    assert page.is_visible("#card"), "Escape cerro tambien la ficha"

if __name__ == "__main__":
    fallos = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for t in (visible_con_foco, no_se_cierra_solo, boton_cierra, escape_no_cierra_ficha):
            page = b.new_page(viewport={"width": 1440, "height": 900})
            try:
                t(page); print("PASS", t.__name__)
            except Exception as e:
                fallos += 1; print("FAIL", t.__name__, "-", (str(e).splitlines() or [repr(e)])[0])
            page.close()
        b.close()
    sys.exit(1 if fallos else 0)
