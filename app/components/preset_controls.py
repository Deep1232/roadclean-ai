import flet as ft


def PresetControls(two_pass_switch: ft.Switch, atten_slider: ft.Slider) -> ft.Container:
    return ft.Container(
        padding=14,
        border_radius=12,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        content=ft.Column(
            spacing=8,
            controls=[
                two_pass_switch,
                ft.Text("Pass 2 Attenuation Limit (--atten-lim-db)", size=12),
                atten_slider,
            ],
        ),
    )
