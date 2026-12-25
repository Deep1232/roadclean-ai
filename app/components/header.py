import flet as ft


def Header() -> ft.Container:
    return ft.Container(
        padding=18,
        border_radius=16,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=["#1B2838", "#0F172A"],
        ),
        border=ft.border.all(1, "#2A3B52"),
        content=ft.Column(
            spacing=8,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=10,
                            controls=[
                                ft.Container(
                                    padding=9,
                                    border_radius=12,
                                    bgcolor="#F59E0B22",
                                    content=ft.Icon(
                                        ft.Icons.GRAPHIC_EQ,
                                        color="#FBBF24",
                                        size=24,
                                    ),
                                ),
                                ft.Text(
                                    "RoadClean AI",
                                    size=22,
                                    weight=ft.FontWeight.BOLD,
                                    color="#F8FAFC",
                                ),
                            ],
                        ),
                        ft.Container(
                            padding=ft.padding.symmetric(horizontal=10, vertical=4),
                            border_radius=20,
                            bgcolor="#10B98124",
                            border=ft.border.all(1, "#10B98166"),
                            content=ft.Text(
                                "DFNet3 • 48 kHz",
                                size=11,
                                weight=ft.FontWeight.W_600,
                                color="#34D399",
                            ),
                        ),
                    ],
                ),
                ft.Text(
                    "Studio voice isolation for roadside cars, bikes, wind & sharp horns",
                    size=12,
                    color="#94A3B8",
                ),
            ],
        ),
    )
