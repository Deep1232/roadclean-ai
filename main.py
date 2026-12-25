import os
import stat
import threading
import flet as ft
from app.components.file_picker_card import FilePickerCard
from app.components.header import Header
from app.components.preset_controls import PresetControls
from app.components.run_panel import RunPanel
from app.services.audio_pipeline import run_roadclean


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
        return f"Ready • {size_mb:.1f} MB • Output saves as *_roadclean.mp4"
    return "Tap Browse to select a video from Gallery or Files"


def main(page: ft.Page) -> None:
    page.title = "RoadClean AI"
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
