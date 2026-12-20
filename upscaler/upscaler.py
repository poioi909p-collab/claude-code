"""가벼운 업스케일러: 사진·영상 화질을 올리는 윈도우 프로그램.

AI 계산은 Real-ESRGAN ncnn-vulkan(engine 폴더)이 하고, 영상은 ffmpeg로 프레임을 나눴다 합친다.
모두 이 PC 안에서 처리하며 인터넷을 쓰지 않는다.
"""
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from PIL import Image

APP_NAME = "가벼운 업스케일러"
HERE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))  # PyInstaller로 묶였을 때도 동작
EXE = ".exe" if os.name == "nt" else ""
ENGINE_DIR = HERE / "engine"
ENGINE = ENGINE_DIR / f"realesrgan-ncnn-vulkan{EXE}"
FFMPEG = ENGINE_DIR / f"ffmpeg{EXE}"
FFPROBE = ENGINE_DIR / f"ffprobe{EXE}"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # 윈도우에서 검은 콘솔 창이 뜨지 않게

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm"}

# 버튼 이름 -> (고정 배율, 목표 긴 변 px, 그림/애니 모델)
PRESETS = {
    "2배 키우기": (2, None, False),
    "4배 키우기 (인쇄용)": (4, None, False),
    "배경화면 4K": (None, 3840, False),
    "SNS용 (긴 변 1080px)": (None, 1080, False),
    "그림·애니 4배": (4, None, True),
}


def pick_scale(size, fixed, target):
    """AI로 키울 배율(2~4). 목표 크기가 있으면 그 크기를 넘는 가장 작은 배율을 고른다."""
    if fixed:
        return fixed
    need = target / max(size)
    return next((s for s in (2, 3, 4) if s >= need), 4)


def final_size(size, scale, target):
    w, h = size
    k = target / max(w, h) if target else scale
    return max(1, round(w * k)), max(1, round(h * k))


def model_for(scale, best, anime):
    """(모델 이름, 모델이 키우는 배율). 빠른 모드는 가벼운 모델, 최고화질은 무거운 4배 모델."""
    if anime:
        return "realesrgan-x4plus-anime", 4
    if best:
        return "realesrgan-x4plus", 4
    return f"realesr-animevideov3-x{scale}", scale


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
    if r.returncode:
        raise RuntimeError(f"{Path(str(cmd[0])).name} 실패:\n{r.stderr[-800:]}")
    return r.stdout


def upscale(src, dst, model, native, tick=None):
    """엔진 실행. src/dst는 파일 또는 폴더. 엔진이 진행률을 많이 찍으므로 로그는 파일로 받는다."""
    with tempfile.TemporaryFile() as log:
        p = subprocess.Popen([str(ENGINE), "-i", str(src), "-o", str(dst), "-n", model,
                              "-s", str(native), "-m", str(ENGINE_DIR / "models"), "-f", "png"],
                             stdout=subprocess.DEVNULL, stderr=log, creationflags=NO_WINDOW)
        while p.poll() is None:
            if tick:
                tick()
            time.sleep(0.5)
        log.seek(0)
        err = log.read().decode("utf-8", "replace")
    if p.returncode or not Path(dst).exists():
        raise RuntimeError(f"AI 엔진 실패 (그래픽 드라이버가 Vulkan을 지원하는지 확인하세요):\n{err[-800:]}")


def process_image(path, out_dir, fixed, target, best, anime):
    with Image.open(path) as im:
        size = im.size
    scale = pick_scale(size, fixed, target)
    model, native = model_for(scale, best, anime)
    ext = path.suffix.lower() if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"} else ".png"
    out = out_dir / f"{path.stem}_업스케일{ext}"
    with tempfile.TemporaryDirectory() as tmp:
        # 엔진에는 영문 임시 경로만 넘긴다: 한글·특수문자 파일명 문제를 피하려고
        src, dst = Path(tmp) / f"in{path.suffix.lower()}", Path(tmp) / "out.png"
        shutil.copyfile(path, src)
        upscale(src, dst, model, native)
        with Image.open(dst) as im:
            im.load()
            want = final_size(size, scale, target)
            result = im if im.size == want else im.resize(want, Image.LANCZOS)
            if ext in {".jpg", ".jpeg"}:
                result.convert("RGB").save(out, quality=95)
            else:
                result.save(out)
    return out


def even(n):
    return n - n % 2  # 영상 코덱(H.264)은 가로·세로가 짝수여야 한다


def process_video(path, out_dir, fixed, target, best, anime, tick=None):
    info = dict(line.split("=", 1) for line in run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,avg_frame_rate", "-of", "default=noprint_wrappers=1", path]).split())
    size = int(info["width"]), int(info["height"])
    scale = pick_scale(size, fixed, target)
    model, native = model_for(scale, best, anime)
    w, h = final_size(size, scale, target)
    out = out_dir / f"{path.stem}_업스케일.mp4"
    # shortcut: 모든 프레임을 PNG로 풀어 디스크를 많이 쓰고(1분 1080p ≈ 수 GB), 가변 프레임 영상은 타이밍이 조금 어긋날 수 있다. 긴 영상 판매 전에 구간 단위 처리로 바꿀 것.
    with tempfile.TemporaryDirectory() as tmp:
        frames_in, frames_out = Path(tmp) / "in", Path(tmp) / "out"
        frames_in.mkdir()
        frames_out.mkdir()
        run([FFMPEG, "-v", "error", "-i", path, "-fps_mode", "passthrough", frames_in / "%08d.png"])
        total = len(os.listdir(frames_in))
        upscale(frames_in, frames_out, model, native,
                tick and (lambda: tick(len(os.listdir(frames_out)), total)))
        run([FFMPEG, "-v", "error", "-y", "-framerate", info["avg_frame_rate"],
             "-i", frames_out / "%08d.png", "-i", path, "-map", "0:v", "-map", "1:a?",
             "-vf", f"scale={even(w)}:{even(h)}:flags=lanczos", "-c:v", "libx264", "-crf", "18",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out])
    return out


def collect(paths):
    """고른 파일·폴더에서 처리할 사진과 영상만 모은다 (폴더는 바로 아래 파일만)."""
    found = []
    for p in map(Path, paths):
        for f in (sorted(p.iterdir()) if p.is_dir() else [p]):
            if f.is_file() and f.suffix.lower() in IMAGE_EXT | VIDEO_EXT:
                found.append(f)
    return found


def main():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title(APP_NAME)
    root.geometry("480x460")
    root.resizable(False, False)
    files, events = [], queue.Queue()
    preset = tk.StringVar(value=next(iter(PRESETS)))
    best = tk.BooleanVar(value=False)
    picked = tk.StringVar(value="아직 고른 파일이 없어요.")
    status = tk.StringVar(value="사진이나 영상을 고르세요.")
    pad = {"padx": 16, "pady": 4, "anchor": "w"}

    def set_files(paths):
        files[:] = collect(paths)
        picked.set(f"{len(files)}개 골랐어요." if files else "사진·영상 파일이 없어요.")

    def pick_files():
        exts = " ".join(f"*{e}" for e in sorted(IMAGE_EXT | VIDEO_EXT))
        chosen = filedialog.askopenfilenames(title="사진·영상 고르기", filetypes=[("사진·영상", exts)])
        if chosen:
            set_files(chosen)

    def pick_folder():
        chosen = filedialog.askdirectory(title="폴더 고르기")
        if chosen:
            set_files([chosen])

    def work(jobs, fixed, target, anime, best_on):
        done_dirs = set()
        for i, f in enumerate(jobs):
            out_dir = f.parent / "업스케일 결과"
            out_dir.mkdir(exist_ok=True)
            done_dirs.add(out_dir)
            events.put(("status", f"{i + 1}/{len(jobs)} 처리 중: {f.name}", i))
            try:
                if f.suffix.lower() in VIDEO_EXT:
                    process_video(f, out_dir, fixed, target, best_on, anime,
                                  lambda d, t, i=i: events.put(("status", f"{i + 1}/{len(jobs)} 영상 {d}/{t} 프레임", i + d / max(t, 1))))
                else:
                    process_image(f, out_dir, fixed, target, best_on, anime)
            except Exception as e:  # 한 파일이 실패해도 나머지는 계속
                events.put(("error", f"{f.name}\n{e}", i + 1))
        events.put(("done", done_dirs, len(jobs)))

    def start():
        if not files:
            messagebox.showinfo(APP_NAME, "먼저 사진이나 영상을 골라 주세요.")
            return
        missing = [p.name for p in (ENGINE, FFMPEG, FFPROBE) if not p.exists()]
        if missing:
            messagebox.showerror(APP_NAME, f"프로그램 파일이 빠졌어요: {', '.join(missing)}\n다시 설치해 주세요.")
            return
        start_btn.config(state="disabled")
        bar.config(maximum=len(files), value=0)
        fixed, target, anime = PRESETS[preset.get()]
        threading.Thread(target=work, args=(list(files), fixed, target, anime, best.get()), daemon=True).start()

    def poll():
        errors = []
        while not events.empty():
            kind, msg, value = events.get()
            bar.config(value=value)
            if kind == "status":
                status.set(msg)
            elif kind == "error":
                errors.append(msg)
            else:
                start_btn.config(state="normal")
                status.set("끝났어요! 결과는 '업스케일 결과' 폴더에 있어요.")
                if os.name == "nt":
                    for d in msg:
                        os.startfile(d)
        for msg in errors:
            messagebox.showerror(APP_NAME, f"이 파일은 실패했어요:\n{msg}")
        root.after(200, poll)

    tk.Label(root, text="1. 사진·영상 고르기", font=("", 11, "bold")).pack(**pad)
    row = tk.Frame(root)
    row.pack(**pad)
    tk.Button(row, text="파일 고르기", command=pick_files, width=14).pack(side="left")
    tk.Button(row, text="폴더 고르기", command=pick_folder, width=14).pack(side="left", padx=8)
    tk.Label(root, textvariable=picked, fg="#555").pack(**pad)

    tk.Label(root, text="2. 어떻게 키울까요?", font=("", 11, "bold")).pack(**pad)
    for name in PRESETS:
        tk.Radiobutton(root, text=name, value=name, variable=preset).pack(padx=28, anchor="w")
    tk.Checkbutton(root, text="최고화질 모드 (더 선명하지만 느려요)", variable=best).pack(**pad)

    start_btn = tk.Button(root, text="3. 시작", command=start, width=30, height=2)
    start_btn.pack(pady=10)
    bar = ttk.Progressbar(root, length=440)
    bar.pack(padx=16)
    tk.Label(root, textvariable=status, wraplength=440, justify="left").pack(**pad)

    poll()
    root.mainloop()


if __name__ == "__main__":
    main()
