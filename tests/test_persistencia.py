import json

import pytest

from src.modelo import TodoList
from src.persistencia import PersistenciaJSON


class TestPersistenciaJSON:
    def test_cargar_sin_archivo_retorna_lista_vacia(self, tmp_path):
        p = PersistenciaJSON(str(tmp_path / "no-existe.json"))
        tl = p.cargar()
        assert isinstance(tl, TodoList)
        assert tl.filtrar() == []

    def test_guardar_y_cargar_lista_vacia(self, tmp_path):
        ruta = str(tmp_path / "tareas.json")
        p = PersistenciaJSON(ruta)
        tl = TodoList()
        p.guardar(tl)
        assert tmp_path.joinpath("tareas.json").exists()
        tl_cargada = p.cargar()
        assert tl_cargada.filtrar() == []

    def test_guardar_y_cargar_con_tareas(self, tmp_path):
        ruta = str(tmp_path / "tareas.json")
        p = PersistenciaJSON(ruta)
        tl = TodoList()
        t1 = tl.agregar("Hacer la compra")
        t2 = tl.agregar("Estudiar Flet")
        tl.toggle(t1.id)
        p.guardar(tl)

        tl_cargada = p.cargar()
        assert len(tl_cargada.filtrar()) == 2
        assert tl_cargada.pendientes == 1

        tareas = tl_cargada.filtrar("completadas")
        assert len(tareas) == 1
        assert tareas[0].texto == "Hacer la compra"

    def test_archivo_json_es_valido(self, tmp_path):
        ruta = str(tmp_path / "tareas.json")
        p = PersistenciaJSON(ruta)
        tl = TodoList()
        t = tl.agregar("Tarea de prueba")
        p.guardar(tl)

        with open(ruta, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert len(data) == 1
        assert data[0]["texto"] == "Tarea de prueba"
        assert data[0]["id"] == t.id
