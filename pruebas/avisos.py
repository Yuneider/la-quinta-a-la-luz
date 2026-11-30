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

SALIR = "document.documentElement.dispatchEvent(new MouseEvent('mouseout',{clientY:-1,relatedTarget:null,bubbles:true}))"

def salida_arriba_avisa_con_pausa(page):
    boot(page); page.click("#cartaGo")
    page.mouse.move(700, 300); page.evaluate(SALIR)
    page.wait_for_selector("#toast:not([hidden])", timeout=2000)
    assert "luz de la verdad" in page.inner_text("#toast")
    assert "uv" in page.get_attribute("#toastBox", "class").split()
    assert page.inner_text("#toastGo") == "Ver la luz"
    assert page.is_visible("#toastAlt") and page.inner_text("#toastAlt") == "Seguir ciego"
    page.click("#toastGo")
    clases = page.get_attribute("#uvsweep", "class").split()
    assert "on" in clases and "ciego" not in clases, "Ver la luz no lanzo el haz"
    page.evaluate(SALIR)
    page.wait_for_timeout(500)
    assert not page.is_visible("#toast"), "el aviso de salida se repitio sin pausa"
    page.evaluate("proximaSalida = 0"); page.evaluate(SALIR)
    page.wait_for_selector("#toast:not([hidden])", timeout=2000)
    page.click("#toastGo")
    page.evaluate("document.getElementById('uvsweep').classList.remove('on')")
    page.evaluate("toast('x')")
    assert page.inner_text("#toastGo") == "Entendido"
    assert not page.is_visible("#toastAlt")
    assert "uv" not in page.get_attribute("#toastBox", "class").split()
    page.click("#toastGo")
    assert "on" not in page.get_attribute("#uvsweep", "class").split(), "un aviso normal lanzo el haz"

def escape_en_salida_sin_efecto(page):
    boot(page); page.click("#cartaGo")
    page.mouse.move(700, 300); page.evaluate(SALIR)
    page.wait_for_selector("#toast:not([hidden])", timeout=2000)
    page.keyboard.press("Escape")
    page.wait_for_selector("#toast", state="hidden", timeout=2000)
    assert "on" not in page.get_attribute("#uvsweep", "class").split(), "Escape lanzo el haz"

def seguir_ciego_cierra(page):
    boot(page); page.click("#cartaGo")
    page.mouse.move(700, 300); page.evaluate(SALIR)
    page.wait_for_function("document.activeElement.id === 'toastGo'", timeout=2000)
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.id") == "toastAlt"
    page.click("#toastAlt")
    page.wait_for_selector("#toast", state="hidden", timeout=2000)
    clases = page.get_attribute("#uvsweep", "class").split()
    assert "on" in clases and "ciego" in clases
    assert "La verdad seguirá aquí" in page.text_content("#uvsweepMsg")

def salida_con_carta_abierta_no_avisa(page):
    boot(page); page.wait_for_selector("#carta.open", timeout=5000); page.evaluate(SALIR); page.wait_for_timeout(500)
    assert not page.is_visible("#toast"), "avisó con la carta abierta"

if __name__ == "__main__":
    fallos = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for t in (visible_con_foco, no_se_cierra_solo, boton_cierra, escape_no_cierra_ficha, salida_arriba_avisa_con_pausa, seguir_ciego_cierra, escape_en_salida_sin_efecto, salida_con_carta_abierta_no_avisa):
            page = b.new_page(viewport={"width": 1440, "height": 900})
            try:
                t(page); print("PASS", t.__name__)
            except Exception as e:
                fallos += 1; print("FAIL", t.__name__, "-", (str(e).splitlines() or [repr(e)])[0])
            page.close()
        b.close()
    sys.exit(1 if fallos else 0)
