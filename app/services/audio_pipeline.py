import os
import shutil
import stat
import subprocess
from pathlib import Path
from typing import Callable

HORN_FILTER = (
    "highpass=f=135:poles=2,"
    "lowpass=f=6800:poles=2,"
    "equalizer=f=450:t=q:w=4:g=-7,"
    "equalizer=f=2400:t=q:w=3.5:g=-6,"
    "equalizer=f=3200:t=q:w=4:g=-6"
)

MASTER_FILTER = (
    "agate=threshold=0.025:ratio=4:attack=8:release=160:range=0.12,"
    "acompressor=threshold=-18dB:ratio=3:attack=8:release=100,"
    "loudnorm=I=-16:TP=-1.5:LRA=11"
)

def _ensure_exec(path: str) -> str:
    if os.path.isfile(path):
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path

def run_roadclean(
    input_video: str,
    bin_dir: str,
    work_dir: str,
    two_pass: bool,
    atten_lim_db: int,
    on_log: Callable[[str], None],
) -> str:
    src = Path(input_video)
    out_video = str(src.with_name(f"{src.stem}_roadclean.mp4"))

    bundled_ffmpeg = os.path.join(bin_dir, "ffmpeg")
    ffmpeg = _ensure_exec(bundled_ffmpeg) if os.path.isfile(bundled_ffmpeg) else (shutil.which("ffmpeg") or bundled_ffmpeg)
    df_bin = _ensure_exec(os.path.join(bin_dir, "deep-filter"))
    model = os.path.join(bin_dir, "DeepFilterNet3_onnx.tar.gz")

    os.makedirs(work_dir, exist_ok=True)
    step0 = os.path.join(work_dir, "step0.wav")
    pass1_dir = os.path.join(work_dir, "pass1")
    pass2_dir = os.path.join(work_dir, "pass2")
    for d in (pass1_dir, pass2_dir):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)

    def exec_cmd(cmd: list[str], label: str) -> None:
        on_log(label)
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr[-500:] or f"{label} failed")

    exec_cmd(
        [ffmpeg, "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "48000", "-af", HORN_FILTER, step0],
        "1/4 Extracting 48kHz audio + horn EQ...",
    )
    exec_cmd(
        [df_bin, "-D", "--pf", "-m", model, "-o", pass1_dir, step0],
        "2/4 Running DeepFilterNet3 Pass 1...",
    )
    clean_wav = str(next(Path(pass1_dir).glob("*.wav")))

    if two_pass:
        exec_cmd(
            [
                df_bin,
                "-D",
                "--pf",
                "--atten-lim-db",
                str(atten_lim_db),
                "-m",
                model,
                "-o",
                pass2_dir,
                clean_wav,
            ],
            f"3/4 Running DeepFilterNet3 Pass 2 (--atten-lim-db {atten_lim_db})...",
        )
        clean_wav = str(next(Path(pass2_dir).glob("*.wav")))

    exec_cmd(
        [
            ffmpeg,
            "-y",
            "-i",
            str(src),
            "-i",
            clean_wav,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-af",
            MASTER_FILTER,
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-b:a",
            "192k",
            out_video,
        ],
        "4/4 Merging cleaned audio + gate + loudnorm...",
    )

    shutil.rmtree(work_dir, ignore_errors=True)
    on_log(f"Done: {out_video}")
    return out_video
