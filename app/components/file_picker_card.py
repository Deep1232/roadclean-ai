import flet as ft


def FilePickerCard(
    path_input: ft.TextField,
    file_meta: ft.Text,
    on_pick_video,
    on_pick_audio,
    on_camera_click,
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
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            "Select Media",
                            size=15,
                            weight=ft.FontWeight.W_600,
                            color="#F1F5F9",
                        ),
                        ft.TextButton("Camera Clip", on_click=on_camera_click),
                    ],
                ),
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Button(
                            "Choose Video",
                            icon=ft.Icons.VIDEO_FILE,
                            bgcolor="#F59E0B",
                            color="#0B1120",
                            height=44,
                            expand=True,
                            on_click=on_pick_video,
                        ),
                        ft.Button(
                            "Choose Audio",
                            icon=ft.Icons.AUDIO_FILE,
                            bgcolor="#1E293B",
                            color="#FBBF24",
                            height=44,
                            expand=True,
                            on_click=on_pick_audio,
                        ),
                    ],
                ),
                path_input,
                file_meta,
            ],
        ),
    )
