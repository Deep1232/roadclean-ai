import flet as ft


def RunPanel(
    run_btn: ft.ElevatedButton,
    progress_bar: ft.ProgressBar,
    stage_text: ft.Text,
    status_log: ft.Text,
) -> ft.Container:
    return ft.Container(
        padding=16,
        border_radius=16,
        bgcolor="#111827",
        border=ft.Border.all(1, "#1F2937"),
        content=ft.Column(
            spacing=12,
            controls=[
                run_btn,
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Pipeline Progress", size=12, color="#94A3B8"),
                        stage_text,
                    ],
                ),
                progress_bar,
                ft.Container(
                    height=135,
                    padding=12,
                    border_radius=12,
                    bgcolor="#020617",
                    border=ft.Border.all(1, "#1E293B"),
                    content=ft.Column(
                        scroll=ft.ScrollMode.AUTO,
                        controls=[status_log],
                    ),
                ),
            ],
        ),
    )
