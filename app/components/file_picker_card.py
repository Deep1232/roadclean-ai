import flet as ft


def FilePickerCard(
    path_input: ft.TextField,
    file_meta: ft.Text,
    on_pick_click,
    on_camera_click,
) -> ft.Container:
    return ft.Container(
        padding=16,
        border_radius=16,
        bgcolor="#111827",
        border=ft.border.all(1, "#1F2937"),
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=8,
                            controls=[
                                ft.Icon(ft.Icons.VIDEO_LIBRARY, color="#FBBF24", size=18),
                                ft.Text(
                                    "Source Video",
                                    size=15,
                                    weight=ft.FontWeight.W_600,
                                    color="#F1F5F9",
                                ),
                            ],
                        ),
                        ft.Row(
                            spacing=6,
                            controls=[
                                ft.TextButton(
                                    "Camera Clip",
                                    icon=ft.Icons.CAMERA_ALT,
                                    on_click=on_camera_click,
                                ),
                                ft.ElevatedButton(
                                    "Browse",
                                    icon=ft.Icons.FOLDER_OPEN,
                                    bgcolor="#F59E0B",
                                    color="#0B1120",
                                    on_click=on_pick_click,
                                ),
                            ],
                        ),
                    ],
                ),
                path_input,
                file_meta,
            ],
        ),
    )
