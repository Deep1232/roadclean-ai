import os
import stat
import threading
import flet as ft
from app.components.header import Header
from app.components.preset_controls import PresetControls
from app.services.audio_pipeline import run_roadclean


def prepare_bins(page: ft.Page) -> str:
    base = os.path.dirname(os.path.abspath(__file__))
    bin_dir = os.path.join(base, "assets", "bin")
    df_bin = os.path.join(bin_dir, "deep-filter")
    if os.path.exists(df_bin):
        os.chmod(df_bin, os.stat(df_bin).st_mode | stat.S_IXUSR)
    return bin_dir


def main(page: ft.Page) -> None:
    page.title = "RoadClean AI"
    page.theme_mode = ft.ThemeMode.DARK
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 16

    bin_dir = prepare_bins(page)
    work_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tmp_work")

    path_input = ft.TextField(
        label="Video path",
        value="/sdcard/DCIM/Camera/VID20261225194114.mp4",
        expand=True,
    )
    two_pass_switch = ft.Switch(label="2-Pass Roadside Horn Filter", value=True)
    atten_slider = ft.Slider(min=20, max=100, divisions=8, value=100, label="{value} dB")
    status_log = ft.Text("Ready.", selectable=True, size=12)
    run_btn = ft.ElevatedButton("Clean Video Audio", icon=ft.Icons.GRAPHIC_EQ)

    def log(msg: str) -> None:
        status_log.value = f"{status_log.value}\n{msg}"
        page.update()

    def start_clean(_: ft.ControlEvent) -> None:
        run_btn.disabled = True
        status_log.value = "Starting..."
        page.update()

        def worker() -> None:
            try:
                run_roadclean(
                    input_video=path_input.value.strip(),
                    bin_dir=bin_dir,
                    work_dir=work_dir,
                    two_pass=bool(two_pass_switch.value),
                    atten_lim_db=int(atten_slider.value or 100),
                    on_log=log,
                )
            except Exception as exc:
                log(f"Error: {exc}")
            finally:
                run_btn.disabled = False
                page.update()

        threading.Thread(target=worker, daemon=True).start()

    run_btn.on_click = start_clean

    page.add(
        Header(),
        path_input,
        PresetControls(two_pass_switch, atten_slider),
        run_btn,
        ft.Container(
            padding=12,
            border_radius=10,
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
            content=status_log,
        ),
    )


ft.run(main)
