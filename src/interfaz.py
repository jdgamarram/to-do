import asyncio

import flet as ft

from src.modelo import TodoList
from src.persistencia import PersistenciaJSON


FILTROS = {"todas": "Todas", "activas": "Activas", "completadas": "Completadas"}


class TodoApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.persistencia = PersistenciaJSON()
        self.lista = self.persistencia.cargar()
        self.filtro_actual = "todas"

        page.title = "Lista de Tareas"
        page.theme_mode = ft.ThemeMode.LIGHT
        page.window.width = 600
        page.window.height = 700
        page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

        self.input_nueva = ft.TextField(
            hint_text="¿Qué tarea necesitas hacer?",
            expand=True,
            on_submit=self._agregar_tarea,
        )
        self.btn_agregar = ft.IconButton(
            icon=ft.icons.Icons.ADD_CIRCLE_OUTLINE,
            tooltip="Añadir tarea",
            on_click=self._agregar_tarea,
        )
        self.lista_views = {
            "todas": ft.ListView(expand=True, spacing=10, padding=10),
            "activas": ft.ListView(expand=True, spacing=10, padding=10),
            "completadas": ft.ListView(expand=True, spacing=10, padding=10),
        }
        self.txt_pendientes = ft.Text("0 tareas pendientes")

        page.add(
            ft.Column(
                [
                    ft.Row([self.input_nueva, self.btn_agregar]),
                    ft.Tabs(
                        selected_index=0,
                        length=3,
                        on_change=self._cambiar_filtro,
                        expand=True,
                        content=ft.Column(
                            expand=True,
                            controls=[
                                ft.TabBar(
                                    tabs=[
                                        ft.Tab(label="Todas"),
                                        ft.Tab(label="Activas"),
                                        ft.Tab(label="Completadas"),
                                    ],
                                ),
                                ft.TabBarView(
                                    expand=True,
                                    controls=[
                                        self.lista_views["todas"],
                                        self.lista_views["activas"],
                                        self.lista_views["completadas"],
                                    ],
                                ),
                            ],
                        ),
                    ),
                    ft.Divider(height=1),
                    ft.Row(
                        [self.txt_pendientes],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ],
                expand=True,
            )
        )

        self._refrescar_vista()

    def _agregar_tarea(self, e=None):
        texto = self.input_nueva.value.strip()
        if not texto:
            return
        self.lista.agregar(texto)
        self.input_nueva.value = ""
        asyncio.ensure_future(self.input_nueva.focus())
        self._refrescar_vista()
        self.persistencia.guardar(self.lista)

    def _eliminar_tarea(self, tarea_id: str):
        self.lista.eliminar(tarea_id)
        self._refrescar_vista()
        self.persistencia.guardar(self.lista)

    def _toggle_tarea(self, tarea_id: str):
        self.lista.toggle(tarea_id)
        self._refrescar_vista()
        self.persistencia.guardar(self.lista)

    def _cambiar_filtro(self, e):
        claves = list(FILTROS.keys())
        self.filtro_actual = claves[e.data]

    def _refrescar_vista(self):
        for estado, lista_view in self.lista_views.items():
            tareas = self.lista.filtrar(estado)
            lista_view.controls.clear()
            for t in tareas:
                checkbox = ft.Checkbox(
                    value=t.completada,
                    on_change=lambda _, tid=t.id: self._toggle_tarea(tid),
                )
                texto = ft.Text(
                    t.texto,
                    expand=True,
                    style=ft.TextStyle(
                        decoration=ft.TextDecoration.LINE_THROUGH if t.completada else None,
                    ),
                )
                btn_eliminar = ft.IconButton(
                    icon=ft.icons.Icons.DELETE_OUTLINE,
                    tooltip="Eliminar tarea",
                    on_click=lambda _, tid=t.id: self._eliminar_tarea(tid),
                )
                lista_view.controls.append(
                    ft.Row([checkbox, texto, btn_eliminar], vertical_alignment=ft.CrossAxisAlignment.CENTER)
                )

        pendientes = self.lista.pendientes
        self.txt_pendientes.value = (
            f"{pendientes} tarea{'s' if pendientes != 1 else ''} pendiente{'s' if pendientes != 1 else ''}"
        )
        self.page.update()


def main():
    ft.app(target=TodoApp)
