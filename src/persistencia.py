import json
from pathlib import Path

from src.modelo import TodoList


class PersistenciaJSON:
    def __init__(self, ruta: str = "tareas.json"):
        self._ruta = Path(ruta)

    def guardar(self, lista: TodoList) -> None:
        with open(self._ruta, "w", encoding="utf-8") as f:
            json.dump(lista.to_dict(), f, ensure_ascii=False, indent=2)

    def cargar(self) -> TodoList:
        if not self._ruta.exists():
            return TodoList()
        with open(self._ruta, "r", encoding="utf-8") as f:
            data = json.load(f)
        return TodoList.from_dict(data)
