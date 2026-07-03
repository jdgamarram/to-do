# To-Do App

Aplicación de lista de tareas construida con [Flet](https://flet.dev/) (Python).

## Características

- Agregar, eliminar y marcar tareas como completadas
- Filtrar tareas: todas, activas o completadas
- Contador de tareas pendientes
- Persistencia en archivo JSON
- Interfaz gráfica moderna con Flet

## Requisitos

- Python 3.10+
- [Poetry](https://python-poetry.org/) o pip

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

## Ejecutar pruebas

```bash
# Pruebas unitarias y E2E
pytest

# Solo pruebas E2E
pytest tests/test_e2e.py -v
```

> **Nota**: Los tests E2E requieren el navegador Chromium de Playwright.
> Instalarlo con: `python -m playwright install chromium`

## Estructura del proyecto

```
to-do/
├── main.py                 # Punto de entrada
├── requirements.txt        # Dependencias
├── src/
│   ├── interfaz.py         # Interfaz gráfica (Flet)
│   ├── modelo.py           # Lógica de negocio (Tarea, TodoList)
│   └── persistencia.py     # Persistencia JSON
└── tests/
    ├── test_e2e.py         # Tests E2E con Playwright
    ├── test_modelo.py      # Tests del modelo
    └── test_persistencia.py # Tests de persistencia
```
