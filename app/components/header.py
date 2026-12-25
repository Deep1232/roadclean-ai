import flet as ft


def Header() -> ft.Container:
    return ft.Container(
        padding=16,
        border_radius=12,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        content=ft.Column(
            spacing=4,
            controls=[
                ft.Text("RoadClean AI", size=22, weight=ft.FontWeight.BOLD),
                ft.Text(
                    "DeepFilterNet3 2-Pass + Car/Bike Horn Remover (48 kHz)",
                    size=12,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
            ],
        ),
    )
