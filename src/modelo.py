import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Tarea:
    id: str
    texto: str
    completada: bool = False

    @staticmethod
    def crear(texto: str) -> "Tarea":
        return Tarea(id=str(uuid.uuid4()), texto=texto, completada=False)


class TodoList:
    def __init__(self, tareas: Optional[list[Tarea]] = None):
        self._tareas = tareas or []

    def agregar(self, texto: str) -> Tarea:
        tarea = Tarea.crear(texto)
        self._tareas.append(tarea)
        return tarea

    def eliminar(self, tarea_id: str) -> bool:
        for i, t in enumerate(self._tareas):
            if t.id == tarea_id:
                self._tareas.pop(i)
                return True
        return False

    def toggle(self, tarea_id: str) -> Optional[Tarea]:
        for t in self._tareas:
            if t.id == tarea_id:
                t.completada = not t.completada
                return t
        return None

    def filtrar(self, estado: str = "todas") -> list[Tarea]:
        if estado == "activas":
            return [t for t in self._tareas if not t.completada]
        elif estado == "completadas":
            return [t for t in self._tareas if t.completada]
        return list(self._tareas)

    @property
    def pendientes(self) -> int:
        return sum(1 for t in self._tareas if not t.completada)

    def to_dict(self) -> list[dict]:
        return [
            {"id": t.id, "texto": t.texto, "completada": t.completada}
            for t in self._tareas
        ]

    @classmethod
    def from_dict(cls, data: list[dict]) -> "TodoList":
        return cls([Tarea(**item) for item in data])
