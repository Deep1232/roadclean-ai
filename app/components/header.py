import flet as ft


def Header() -> ft.Container:
    return ft.Container(
        padding=16,
        border_radius=16,
        bgcolor="#0F172A",
        border=ft.Border.all(1, "#2A3B52"),
        content=ft.Column(
            spacing=6,
            controls=[
                ft.Text(
                    "NoiseCleaner",
                    size=22,
                    weight=ft.FontWeight.BOLD,
                    color="#F8FAFC",
                ),
                ft.Text(
                    "DeepFilterNet3 • 48 kHz Voice Isolation",
                    size=11,
                    weight=ft.FontWeight.W_600,
                    color="#34D399",
                ),
                ft.Text(
                    "Remove car, bike, wind & horn noise from video or audio",
                    size=12,
                    color="#94A3B8",
                ),
            ],
        ),
    )
