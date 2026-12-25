import flet as ft


def _tag(label: str) -> ft.Container:
    return ft.Container(
        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
        border_radius=8,
        bgcolor="#1E293B",
        content=ft.Text(label, size=10, color="#CBD5E1"),
    )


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
            spacing=12,
            controls=[
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.Icon(ft.Icons.TUNE, color="#38BDF8", size=18),
                        ft.Text(
                            "Noise Removal Engine",
                            size=15,
                            weight=ft.FontWeight.W_600,
                            color="#F1F5F9",
                        ),
                    ],
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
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
                two_pass_switch,
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Pass 2 Attenuation Limit", size=12, color="#CBD5E1"),
                        atten_label,
                    ],
                ),
                atten_slider,
                ft.Row(
                    wrap=True,
                    spacing=6,
                    controls=[
                        _tag("HP 135 Hz"),
                        _tag("Horn Dip 450/2.4k/3.2k Hz"),
                        _tag("Gate 0.025"),
                        _tag("Loudnorm -16 LUFS"),
                    ],
                ),
            ],
        ),
    )
