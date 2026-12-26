import glob
import os
import shutil
import subprocess
from pathlib import Path
from typing import Callable

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".opus", ".wma"}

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


def _find_native_bin(so_name: str, bin_dir: str) -> str:
    patterns = [
        f"/data/app/*/com.noisecleaner*/lib/arm64/{so_name}",
        f"/data/app/*/*/com.noisecleaner*/lib/arm64/{so_name}",
        os.path.join(bin_dir, so_name),
    ]
    for pat in patterns:
        matches = glob.glob(pat)
        if matches:
            return matches[0]
    if os.path.isfile("/proc/self/maps"):
        with open("/proc/self/maps", "r", errors="ignore") as fh:
            for line in fh:
                if "/lib/arm64/" in line:
                    idx = line.find("/data/")
                    if idx != -1:
                        lib_dir = line[idx:].split("/lib/arm64/")[0] + "/lib/arm64"
                        cand = os.path.join(lib_dir, so_name)
                        if os.path.isfile(cand):
                            return cand
    return os.path.join(bin_dir, so_name)


def run_roadclean(
    input_video: str,
    bin_dir: str,
    work_dir: str,
    two_pass: bool,
    atten_lim_db: int,
    on_log: Callable[[str], None],
) -> str:
    src = Path(input_video)
    is_audio = src.suffix.lower() in AUDIO_EXTS
    out_ext = ".m4a" if is_audio else ".mp4"
    out_file = str(src.with_name(f"{src.stem}_roadclean{out_ext}"))

    ffmpeg = _find_native_bin("libffmpeg.so", bin_dir)
    df_bin = _find_native_bin("libdeepfilter.so", bin_dir)
    model = os.path.join(bin_dir, "DeepFilterNet3_onnx.tar.gz")

    step0 = os.path.join(work_dir, "step0.wav")
    p1 = os.path.join(work_dir, "pass1")
    p2 = os.path.join(work_dir, "pass2")
    for d in (p1, p2):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)

    def run_cmd(cmd: list[str], label: str) -> None:
        on_log(label)
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr[-500:] or f"{label} failed")

    run_cmd(
        [ffmpeg, "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "48000", "-af", HORN_FILTER, step0],
        "1/4 Extracting 48kHz audio + horn EQ...",
    )
    run_cmd(
        [df_bin, "-D", "--pf", "-m", model, "-o", p1, step0],
        "2/4 Running DeepFilterNet3 Pass 1...",
    )
    wav = str(next(Path(p1).glob("*.wav")))

    if two_pass:
        run_cmd(
            [df_bin, "-D", "--pf", "--atten-lim-db", str(atten_lim_db), "-m", model, "-o", p2, wav],
            f"3/4 Running DeepFilterNet3 Pass 2 ({atten_lim_db} dB)...",
        )
        wav = str(next(Path(p2).glob("*.wav")))

    merge_cmd = (
        [ffmpeg, "-y", "-i", wav, "-af", MASTER_FILTER, "-c:a", "aac", "-ar", "48000", "-b:a", "192k", out_file]
        if is_audio
        else [
            ffmpeg, "-y", "-i", str(src), "-i", wav,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-af", MASTER_FILTER,
            "-c:a", "aac", "-ar", "48000", "-b:a", "192k", out_file,
        ]
    )
    run_cmd(merge_cmd, "4/4 Exporting cleaned media + gate + loudnorm...")
    shutil.rmtree(work_dir, ignore_errors=True)
    on_log(f"Done: {out_file}")
    return out_file
