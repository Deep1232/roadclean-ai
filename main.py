import os
import stat
import threading
import flet as ft
from app.components.file_picker_card import FilePickerCard
from app.components.header import Header
from app.components.preset_controls import PresetControls
from app.components.run_panel import RunPanel
from app.services.audio_pipeline import run_noisecleaner


DEFAULT_CLIP = "/sdcard/DCIM/Camera/VID20261225194114.mp4"


def prepare_bins() -> str:
    base = os.path.dirname(os.path.abspath(__file__))
    bin_dir = os.path.join(base, "assets", "bin")
    df_bin = os.path.join(bin_dir, "deep-filter")
    if os.path.exists(df_bin):
        os.chmod(df_bin, os.stat(df_bin).st_mode | stat.S_IXUSR)
    return bin_dir


def format_file_meta(path: str) -> str:
    if os.path.isfile(path):
        size_mb = os.path.getsize(path) / (1024 * 1024)
        return f"Ready • {size_mb:.1f} MB • Output saves as *_noisecleaner.mp4"
    return "Tap Browse to select a video from Gallery or Files"


def main(page: ft.Page) -> None:
    page.title = "NoiseCleaner"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#070B14"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 16

    bin_dir = prepare_bins()
    work_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tmp_work")

    path_input = ft.TextField(
        label="Video file path",
        value=DEFAULT_CLIP,
        border_radius=12,
        text_size=12,
        dense=True,
    )
    file_meta = ft.Text(format_file_meta(DEFAULT_CLIP), size=11, color="#94A3B8")

    two_pass_switch = ft.Switch(
        label="2-Pass Roadside Horn Suppression",
        value=True,
        active_color="#F59E0B",
    )
    atten_label = ft.Text("100 dB", size=12, weight=ft.FontWeight.W_600, color="#FBBF24")
    atten_slider = ft.Slider(
        min=20,
        max=100,
        divisions=8,
        value=100,
        active_color="#F59E0B",
        label="{value} dB",
    )

    progress_bar = ft.ProgressBar(value=0, color="#F59E0B", bgcolor="#1E293B", height=7)
    stage_text = ft.Text("Idle", size=11, color="#94A3B8")
    status_log = ft.Text(
        "NoiseCleaner ready. Pick a video and tap Clean Video Audio.",
        selectable=True,
        size=11,
        font_family="monospace",
        color="#CBD5E1",
    )
    run_btn = ft.Button(
        "Clean Video Audio",
        icon=ft.Icons.AUTO_FIX_HIGH,
        bgcolor="#F59E0B",
        color="#0B1120",
        height=48,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=12),
            text_style=ft.TextStyle(size=15, weight=ft.FontWeight.BOLD),
        ),
    )

    def on_slider_change(_: ft.ControlEvent) -> None:
        atten_label.value = f"{int(atten_slider.value or 100)} dB"
        page.update()

    atten_slider.on_change = on_slider_change

    def on_path_change(_: ft.ControlEvent) -> None:
        file_meta.value = format_file_meta(path_input.value.strip())
        page.update()

    path_input.on_change = on_path_change

    def apply_preset(name: str) -> None:
        if name == "horn":
            two_pass_switch.value = True
            atten_slider.value = 100
        elif name == "light":
            two_pass_switch.value = False
            atten_slider.value = 40
        elif name == "max":
            two_pass_switch.value = True
            atten_slider.value = 100
        atten_label.value = f"{int(atten_slider.value)} dB"
        stage_text.value = f"Preset: {name.title()}"
        page.update()

    def log(msg: str) -> None:
        if msg.startswith("1/4"):
            progress_bar.value = 0.25
            stage_text.value = "Step 1/4"
        elif msg.startswith("2/4"):
            progress_bar.value = 0.55
            stage_text.value = "Step 2/4"
        elif msg.startswith("3/4"):
            progress_bar.value = 0.80
            stage_text.value = "Step 3/4"
        elif msg.startswith("4/4"):
            progress_bar.value = 0.92
            stage_text.value = "Step 4/4"
        elif msg.startswith("Done:"):
            progress_bar.value = 1.0
            stage_text.value = "Completed"
        status_log.value = f"{status_log.value}\n{msg}"
        page.update()

    file_picker = ft.FilePicker()
    page.services.append(file_picker)

    async def pick_video(_: ft.ControlEvent) -> None:
        files = await file_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FileType.CUSTOM,
            allowed_extensions=["mp4", "mov", "mkv", "m4v"],
        )
        if files and files[0].path:
            path_input.value = files[0].path
            file_meta.value = format_file_meta(files[0].path)
            log(f"Selected: {files[0].path}")

    def use_camera_default(_: ft.ControlEvent) -> None:
        path_input.value = DEFAULT_CLIP
        file_meta.value = format_file_meta(DEFAULT_CLIP)
        page.update()

    def start_clean(_: ft.ControlEvent) -> None:
        run_btn.disabled = True
        progress_bar.value = 0.08
        stage_text.value = "Starting"
        status_log.value = "Starting roadside noise removal..."
        page.update()

        def worker() -> None:
            try:
                run_noisecleaner(
                    input_video=path_input.value.strip(),
                    bin_dir=bin_dir,
                    work_dir=work_dir,
                    two_pass=bool(two_pass_switch.value),
                    atten_lim_db=int(atten_slider.value or 100),
                    on_log=log,
                )
            except Exception as exc:
                stage_text.value = "Failed"
                log(f"Error: {exc}")
            finally:
                run_btn.disabled = False
                page.update()

        threading.Thread(target=worker, daemon=True).start()

    run_btn.on_click = start_clean

    page.add(
        ft.Column(
            spacing=14,
            controls=[
                Header(),
                FilePickerCard(path_input, file_meta, pick_video, use_camera_default),
                PresetControls(two_pass_switch, atten_slider, atten_label, apply_preset),
                RunPanel(run_btn, progress_bar, stage_text, status_log),
            ],
        )
    )


ft.run(main)
