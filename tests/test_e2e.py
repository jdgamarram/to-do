import os
import threading
import time

import flet as ft
import pytest
import uvicorn
from playwright.sync_api import sync_playwright
from uvicorn import Config, Server

from src.interfaz import TodoApp

APP_URL = "http://127.0.0.1:8765"


def _enable_accessibility(page):
    page.evaluate("""() => {
        const placeholder = document.querySelector("flt-semantics-placeholder");
        if (placeholder) placeholder.dispatchEvent(new MouseEvent("click", {bubbles: true}));
    }""")


def _count_role(page, role):
    return page.evaluate(
        f"document.querySelectorAll('[role=\"{role}\"]').length"
    )


def _clean_tasks(page):
    """Delete all tasks via delete buttons."""
    # Ensure we're on "Todas" tab to see all tasks
    page.locator('[role="tab"]').nth(0).click()
    time.sleep(0.5)
    buttons = page.locator('[role="button"]')
    while buttons.count() > 1:
        buttons.nth(1).click()
        time.sleep(0.3)
        buttons = page.locator('[role="button"]')


@pytest.fixture(scope="session")
def flet_server():
    if os.path.exists("tareas.json"):
        os.remove("tareas.json")

    app = ft.run(TodoApp, export_asgi_app=True)
    config = Config(app=app, host="127.0.0.1", port=8765, log_level="error")
    server = Server(config=config)

    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()
    time.sleep(3)

    yield

    server.should_exit = True
    server_thread.join(timeout=5)


@pytest.fixture
def page(flet_server):
    pw = sync_playwright().start()
    browser = pw.chromium.launch(headless=True, args=["--no-sandbox"])
    context = browser.new_page()
    context.goto(APP_URL, timeout=90000)
    # Wait for Flutter app to fully load (WASM download)
    context.wait_for_selector("flt-semantics-placeholder", timeout=60000)
    _enable_accessibility(context)
    # Wait for semantics to populate
    context.wait_for_selector("flt-semantics input", timeout=30000)
    time.sleep(1)
    yield context
    browser.close()
    pw.stop()


def test_agregar_tarea(page):
    page.locator("flt-semantics input").fill("Comprar pan")
    time.sleep(0.3)
    page.locator('[aria-label="A\u00f1adir tarea"]').click()
    time.sleep(1)

    assert _count_role(page, "checkbox") == 1
    assert _count_role(page, "button") == 2

    _clean_tasks(page)


def test_completar_tarea(page):
    page.locator("flt-semantics input").fill("Tarea test")
    time.sleep(0.3)
    page.locator('[aria-label="A\u00f1adir tarea"]').click()
    time.sleep(1)

    page.locator('[role="checkbox"]').first.click()
    time.sleep(1)

    page.locator('[role="tab"]').nth(2).click()
    time.sleep(1)
    assert _count_role(page, "checkbox") == 1

    _clean_tasks(page)


def test_eliminar_tarea(page):
    page.locator("flt-semantics input").fill("Tarea a eliminar")
    time.sleep(0.3)
    page.locator('[aria-label="A\u00f1adir tarea"]').click()
    time.sleep(1)

    page.locator('[role="button"]').nth(1).click()
    time.sleep(1)

    assert _count_role(page, "checkbox") == 0
    assert _count_role(page, "button") == 1


def test_filtro_activas(page):
    for name in ["Tarea A", "Tarea B"]:
        page.locator("flt-semantics input").fill(name)
        time.sleep(0.3)
        page.locator('[aria-label="A\u00f1adir tarea"]').click()
        time.sleep(0.5)

    page.locator('[role="checkbox"]').first.click()
    time.sleep(1)

    page.locator('[role="tab"]').nth(1).click()
    time.sleep(1)
    assert _count_role(page, "checkbox") == 1

    _clean_tasks(page)


def test_filtro_completadas(page):
    for name in ["Tarea X", "Tarea Y"]:
        page.locator("flt-semantics input").fill(name)
        time.sleep(0.3)
        page.locator('[aria-label="A\u00f1adir tarea"]').click()
        time.sleep(0.5)

    page.locator('[role="checkbox"]').first.click()
    time.sleep(1)

    page.locator('[role="tab"]').nth(2).click()
    time.sleep(1)
    assert _count_role(page, "checkbox") == 1

    _clean_tasks(page)


def test_agregar_tarea_vacia(page):
    page.locator("flt-semantics input").fill("")
    time.sleep(0.3)
    page.locator('[aria-label="A\u00f1adir tarea"]').click()
    time.sleep(1)
    assert _count_role(page, "checkbox") == 0


def test_agregar_tarea_solo_espacios(page):
    page.locator("flt-semantics input").fill("   ")
    time.sleep(0.3)
    page.locator('[aria-label="A\u00f1adir tarea"]').click()
    time.sleep(1)
    assert _count_role(page, "checkbox") == 0


def test_flujo_completo(page):
    for tarea in ["Tarea 1", "Tarea 2", "Tarea 3"]:
        page.locator("flt-semantics input").fill(tarea)
        time.sleep(0.3)
        page.locator('[aria-label="A\u00f1adir tarea"]').click()
        time.sleep(0.5)
    assert _count_role(page, "checkbox") == 3

    page.locator('[role="checkbox"]').first.click()
    time.sleep(0.5)
    page.locator('[role="checkbox"]').nth(2).click()
    time.sleep(1)

    page.locator('[role="tab"]').nth(1).click()
    time.sleep(1)
    assert _count_role(page, "checkbox") == 1

    page.locator('[role="tab"]').nth(2).click()
    time.sleep(1)
    assert _count_role(page, "checkbox") == 2

    page.locator('[role="tab"]').nth(0).click()
    time.sleep(1)
    assert _count_role(page, "checkbox") == 3

    _clean_tasks(page)
    assert _count_role(page, "checkbox") == 0
