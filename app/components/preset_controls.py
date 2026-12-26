import flet as ft


def PresetControls(
    two_pass_switch: ft.Switch,
    atten_slider: ft.Slider,
    atten_label: ft.Text,
    on_preset,
) -> ft.Container:
    return ft.Container(
        padding=16,
        border_radius=16,
        bgcolor="#111827",
        border=ft.Border.all(1, "#1F2937"),
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text(
                    "Noise Removal Engine",
                    size=15,
                    weight=ft.FontWeight.W_600,
                    color="#F1F5F9",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                    controls=[
                        ft.OutlinedButton(
                            "Roadside Horn",
                            on_click=lambda _: on_preset("horn"),
                        ),
                        ft.OutlinedButton(
                            "Light Voice",
                            on_click=lambda _: on_preset("light"),
                        ),
                        ft.OutlinedButton(
                            "Max Silence",
                            on_click=lambda _: on_preset("max"),
                        ),
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            "2-Pass Roadside Horn Filter",
                            size=13,
                            color="#F1F5F9",
                            expand=True,
                        ),
                        two_pass_switch,
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Pass 2 Attenuation", size=12, color="#CBD5E1"),
                        atten_label,
                    ],
                ),
                atten_slider,
            ],
        ),
    )
