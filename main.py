import os
import stat
import threading
import flet as ft
from app.components.file_picker_card import FilePickerCard
from app.components.header import Header
from app.components.preset_controls import PresetControls
from app.components.run_panel import RunPanel
from app.services.audio_pipeline import AUDIO_EXTS, run_roadclean

DEFAULT_CLIP = "/sdcard/DCIM/Camera/VID20261225194114.mp4"


def prepare_bins() -> str:
    base = os.path.dirname(os.path.abspath(__file__))
    bin_dir = os.path.join(base, "assets", "bin")
    for name in ("deep-filter", "ffmpeg"):
        p = os.path.join(bin_dir, name)
        if os.path.isfile(p):
            os.chmod(p, os.stat(p).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return bin_dir


def file_info(path: str) -> str:
    if os.path.isfile(path):
        mb = os.path.getsize(path) / (1024 * 1024)
        ext = ".m4a" if os.path.splitext(path)[1].lower() in AUDIO_EXTS else ".mp4"
        return f"Ready • {mb:.1f} MB • Saves as *_roadclean{ext}"
    return "Tap Choose Video or Choose Audio"


def main(page: ft.Page) -> None:
    page.title = "NoiseCleaner"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#070B14"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = ft.Padding.only(left=14, right=14, top=14, bottom=24)

    bin_dir = prepare_bins()
    work_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tmp_work")

    path_input = ft.TextField(label="Media path", value=DEFAULT_CLIP, border_radius=12, text_size=12, dense=True)
    meta = ft.Text(file_info(DEFAULT_CLIP), size=11, color="#94A3B8")
    two_pass = ft.Switch(value=True, active_color="#F59E0B")
    atten_label = ft.Text("100 dB", size=12, weight=ft.FontWeight.W_600, color="#FBBF24")
    atten_slider = ft.Slider(min=20, max=100, divisions=8, value=100, active_color="#F59E0B", label="{value} dB")
    bar = ft.ProgressBar(value=0, color="#F59E0B", bgcolor="#1E293B", height=7)
    stage = ft.Text("Idle", size=11, color="#94A3B8")
    log_txt = ft.Text("Ready.", selectable=True, size=11, font_family="monospace", color="#CBD5E1")
    run_btn = ft.Button("Clean Noise Now", icon=ft.Icons.AUTO_FIX_HIGH, bgcolor="#F59E0B", color="#0B1120", height=48, width=float("inf"))

    def on_slider(_: ft.ControlEvent) -> None:
        atten_label.value = f"{int(atten_slider.value or 100)} dB"
        page.update()

    def on_path(_: ft.ControlEvent) -> None:
        meta.value = file_info(path_input.value.strip())
        page.update()

    def apply_preset(name: str) -> None:
        two_pass.value = name != "light"
        atten_slider.value = 40 if name == "light" else 100
        atten_label.value = f"{int(atten_slider.value)} dB"
        stage.value = f"Preset: {name.title()}"
        page.update()

    def log(msg: str) -> None:
        steps = {"1/4": 0.25, "2/4": 0.55, "3/4": 0.80, "4/4": 0.92, "Done:": 1.0}
        for key, val in steps.items():
            if msg.startswith(key):
                bar.value = val
                stage.value = "Completed" if key == "Done:" else f"Step {key}"
        log_txt.value = f"{log_txt.value}\n{msg}"
        page.update()

    picker = ft.FilePicker()

    async def pick(exts: list[str], kind: str) -> None:
        picked = await picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=exts,
        )
        if picked and picked[0].path:
            path_input.value = picked[0].path
            meta.value = file_info(picked[0].path)
            log(f"Selected {kind}: {picked[0].path}")

    async def pick_video(_: ft.ControlEvent) -> None:
        await pick(["mp4", "mov", "mkv", "m4v"], "video")

    async def pick_audio(_: ft.ControlEvent) -> None:
        await pick(["mp3", "wav", "m4a", "aac", "ogg", "flac", "opus"], "audio")

    def use_camera(_: ft.ControlEvent) -> None:
        path_input.value = DEFAULT_CLIP
        meta.value = file_info(DEFAULT_CLIP)
        page.update()

    def start(_: ft.ControlEvent) -> None:
        run_btn.disabled = True
        bar.value = 0.08
        stage.value = "Starting"
        log_txt.value = "Starting roadside noise removal..."
        page.update()

        def worker() -> None:
            try:
                run_roadclean(
                    input_video=path_input.value.strip(),
                    bin_dir=bin_dir,
                    work_dir=work_dir,
                    two_pass=bool(two_pass.value),
                    atten_lim_db=int(atten_slider.value or 100),
                    on_log=log,
                )
            except Exception as exc:
                stage.value = "Failed"
                log(f"Error: {exc}")
            finally:
                run_btn.disabled = False
                page.update()

        threading.Thread(target=worker, daemon=True).start()

    atten_slider.on_change = on_slider
    path_input.on_change = on_path
    run_btn.on_click = start

    page.add(
        ft.Column(
            spacing=14,
            controls=[
                Header(),
                FilePickerCard(path_input, meta, pick_video, pick_audio, use_camera),
                PresetControls(two_pass, atten_slider, atten_label, apply_preset),
                RunPanel(run_btn, bar, stage, log_txt),
            ],
        )
    )


ft.run(main)
