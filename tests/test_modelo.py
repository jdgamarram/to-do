import pytest

from src.modelo import Tarea, TodoList


class TestTarea:
    def test_crear_tarea(self):
        t = Tarea.crear("Comprar pan")
        assert t.texto == "Comprar pan"
        assert t.completada is False
        assert len(t.id) > 0

    def test_crear_tarea_id_unico(self):
        t1 = Tarea.crear("Tarea 1")
        t2 = Tarea.crear("Tarea 2")
        assert t1.id != t2.id


class TestTodoList:
    def test_lista_vacia_inicial(self):
        tl = TodoList()
        assert tl.filtrar() == []
        assert tl.pendientes == 0

    def test_agregar_tarea(self):
        tl = TodoList()
        t = tl.agregar("Estudiar Python")
        assert len(tl.filtrar()) == 1
        assert tl.filtrar()[0].texto == "Estudiar Python"
        assert t.texto == "Estudiar Python"

    def test_eliminar_tarea_existente(self):
        tl = TodoList()
        t = tl.agregar("Tarea a eliminar")
        assert tl.eliminar(t.id) is True
        assert tl.filtrar() == []

    def test_eliminar_tarea_inexistente(self):
        tl = TodoList()
        assert tl.eliminar("id-invalido") is False

    def test_toggle_completado(self):
        tl = TodoList()
        t = tl.agregar("Tarea a toggle")
        tl.toggle(t.id)
        assert tl.filtrar()[0].completada is True
        tl.toggle(t.id)
        assert tl.filtrar()[0].completada is False

    def test_toggle_tarea_inexistente_retorna_none(self):
        tl = TodoList()
        assert tl.toggle("id-invalido") is None

    def test_filtrar_todas(self):
        tl = TodoList()
        tl.agregar("Tarea 1")
        tl.agregar("Tarea 2")
        assert len(tl.filtrar("todas")) == 2

    def test_filtrar_activas(self):
        tl = TodoList()
        t1 = tl.agregar("Activa")
        tl.agregar("Completada")
        tl.toggle(t1.id)
        # t1 is toggled to completed, so only "Completada" is active... wait
        # Actually: t1 = "Activa" -> after toggle, it's completed
        # "Completada" is still active (not toggled)
        # So activas should be 1 (the one not toggled)
        activas = tl.filtrar("activas")
        assert len(activas) == 1
        assert activas[0].texto == "Completada"
        assert activas[0].completada is False

    def test_filtrar_completadas(self):
        tl = TodoList()
        t1 = tl.agregar("Tarea 1")
        tl.agregar("Tarea 2")
        tl.toggle(t1.id)
        completadas = tl.filtrar("completadas")
        assert len(completadas) == 1
        assert completadas[0].completada is True

    def test_pendientes(self):
        tl = TodoList()
        tl.agregar("Tarea 1")
        t2 = tl.agregar("Tarea 2")
        tl.agregar("Tarea 3")
        tl.toggle(t2.id)
        assert tl.pendientes == 2

    def test_to_dict(self):
        tl = TodoList()
        t = tl.agregar("Test dict")
        data = tl.to_dict()
        assert len(data) == 1
        assert data[0]["texto"] == "Test dict"
        assert data[0]["completada"] is False
        assert data[0]["id"] == t.id

    def test_from_dict(self):
        data = [{"id": "abc-123", "texto": "Desde dict", "completada": True}]
        tl = TodoList.from_dict(data)
        assert len(tl.filtrar()) == 1
        assert tl.filtrar()[0].texto == "Desde dict"
        assert tl.filtrar()[0].completada is True
        assert tl.filtrar()[0].id == "abc-123"

    def test_from_dict_vacio(self):
        tl = TodoList.from_dict([])
        assert tl.filtrar() == []
        assert tl.pendientes == 0
