"""Rain Line 1080p30 - resumable Blender renderer for ModelScope GPU notebooks.

Run inside Blender (normally started by modelscope/run_render_1080p30.sh):

    RL_BLEND=... RL_FRAMES=... RL_OUT=... \
      blender -b "$BLEND" --python-exit-code 1 --python rain_line_render.py

The scene is rendered exactly as saved (Cycles 192 samples, adaptive 0.025,
OIDN, AgX, compositor mirror, motion blur 0.35) at 1920x1080 / 30 fps.
Only the output format is switched to 8-bit RGB PNG so every finished frame
is saved individually, validated, and resumed automatically after a restart.

Env vars:
  RL_BLEND       path to the .blend                  (required)
  RL_FRAMES      folder for frame_0001.png ...       (required)
  RL_OUT         folder for render_log.txt           (default: parent of RL_FRAMES)
  RL_FPS         expected frame rate                 (default 30)
  RL_FIRST       first frame of the range            (default 1)
  RL_LAST        last frame of the range             (default 900)
  RL_FRAME_LIST  optional comma list, e.g. "221,420" (overrides range, for tests)
  RL_BUDGET_MIN  stop cleanly after this many minutes (default 0 = unlimited)
  RL_MAX_FRAMES  optional cap on frames rendered this run (0 = no cap)
  RL_ALLOW_CPU   set to 1 to fall back to CPU if no NVIDIA GPU is found
"""

import os
import shutil
import time
from pathlib import Path

import bpy

EXPECTED_SIZE = (1920, 1080)


def env_path(name, default=None):
    value = os.environ.get(name, default)
    if not value:
        raise SystemExit(f"error: {name} is not set")
    return Path(value).expanduser()


BLEND = env_path("RL_BLEND")
FRAMES_DIR = env_path("RL_FRAMES")
OUT_DIR = env_path("RL_OUT", str(FRAMES_DIR.parent))
FPS = int(os.environ.get("RL_FPS", "30"))
FIRST = int(os.environ.get("RL_FIRST", "1"))
LAST = int(os.environ.get("RL_LAST", "900"))
FRAME_LIST = os.environ.get("RL_FRAME_LIST", "").strip()
BUDGET_MIN = float(os.environ.get("RL_BUDGET_MIN", "0"))
MAX_FRAMES = int(os.environ.get("RL_MAX_FRAMES", "0"))
ALLOW_CPU = os.environ.get("RL_ALLOW_CPU", "0") == "1"

LOCAL_TMP = Path(os.environ.get("RL_TMP", str(OUT_DIR / "_tmp")))
LOG_PATH = OUT_DIR / "render_log.txt"


def log(message):
    line = time.strftime("[%H:%M:%S] ") + message
    print(line, flush=True)
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError:
        pass


def frame_path(frame):
    return FRAMES_DIR / f"frame_{frame:04d}.png"


def valid_png(path):
    """True only for a complete 1920x1080 PNG (signature, IHDR size, IEND chunk)."""
    try:
        if path.stat().st_size < 1024:
            return False
        with open(path, "rb") as handle:
            head = handle.read(24)
            handle.seek(-12, os.SEEK_END)
            tail = handle.read(12)
        if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
            return False
        width = int.from_bytes(head[16:20], "big")
        height = int.from_bytes(head[20:24], "big")
        return (width, height) == EXPECTED_SIZE and b"IEND" in tail
    except OSError:
        return False


def enable_gpu(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    chosen = None
    listed = []
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            listed = [(device.name, device.type) for device in prefs.devices]
            gpus = [device for device in prefs.devices if device.type == backend]
            if gpus:
                for device in prefs.devices:
                    device.use = device.type == backend
                chosen = backend
                print(
                    f"Using {backend}: " + ", ".join(device.name for device in gpus),
                    flush=True,
                )
                break
        except Exception as exc:  # backend not built / not available
            print(f"backend {backend} unavailable: {exc}", flush=True)
    if chosen is None:
        if ALLOW_CPU:
            scene.cycles.device = "CPU"
            print("WARNING: no GPU found, falling back to CPU (RL_ALLOW_CPU=1)", flush=True)
            return "CPU"
        raise RuntimeError(
            "No OptiX/CUDA GPU found. Make sure the ModelScope notebook is running on a "
            f"GPU instance (nvidia-smi must show a GPU). Cycles devices seen: {listed}"
        )
    scene.cycles.device = "GPU"
    return chosen


def main():
    scene = bpy.context.scene
    render = scene.render
    cycles = scene.cycles

    loaded = Path(bpy.data.filepath).resolve()
    if not loaded.exists() or (BLEND.exists() and loaded != BLEND.resolve()):
        raise RuntimeError(f"Loaded unexpected file: {loaded} (wanted {BLEND})")

    # Guard the intended print profile so a wrong file cannot waste GPU time.
    if render.engine != "CYCLES":
        raise RuntimeError(f"Expected CYCLES, found {render.engine}")
    if (render.resolution_x, render.resolution_y, render.resolution_percentage) != (*EXPECTED_SIZE, 100):
        raise RuntimeError(
            f"Expected 1920x1080 at 100%, found "
            f"{render.resolution_x}x{render.resolution_y} @ {render.resolution_percentage}%"
        )
    if (render.fps, render.fps_base) != (FPS, 1.0):
        raise RuntimeError(f"Expected {FPS} fps, found {render.fps}/{render.fps_base}")
    if (scene.frame_start, scene.frame_end) != (1, LAST):
        raise RuntimeError(f"Expected frames 1-{LAST}, found {scene.frame_start}-{scene.frame_end}")
    if not render.use_compositing:
        raise RuntimeError("Compositor is disabled; the mirrored print would be wrong")
    if not render.use_motion_blur:
        raise RuntimeError("Motion blur is disabled")

    backend = enable_gpu(scene)

    # Render individual PNG frames instead of a movie, so progress survives disconnects.
    image = render.image_settings
    if hasattr(image, "media_type"):
        image.media_type = "IMAGE"
    image.file_format = "PNG"
    image.color_mode = "RGB"
    image.color_depth = "8"
    image.compression = 15
    render.use_file_extension = True
    render.use_overwrite = True
    render.use_placeholder = False

    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LOCAL_TMP.mkdir(parents=True, exist_ok=True)

    if FRAME_LIST:
        frames = sorted({int(part) for part in FRAME_LIST.replace(" ", "").split(",") if part})
        bad = [frame for frame in frames if not 1 <= frame <= LAST]
        if bad:
            raise RuntimeError(f"RL_FRAME_LIST has frames outside 1-{LAST}: {bad}")
    else:
        frames = list(range(FIRST, LAST + 1))

    missing = [frame for frame in frames if not valid_png(frame_path(frame))]
    log(
        f"Scene OK: {loaded.name} | {EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]} @ {FPS} fps | "
        f"Cycles {cycles.samples} samples | denoise {cycles.use_denoising} | "
        f"compositor {render.use_compositing} | motion blur {render.use_motion_blur} | "
        f"GPU backend {backend} | device {cycles.device}"
    )
    log(
        f"Requested {len(frames)} frame(s) [{frames[0]}..{frames[-1]}]: "
        f"{len(frames) - len(missing)} already stored, {len(missing)} to render"
    )
    if not missing:
        log("ALL REQUESTED FRAMES COMPLETE")
        return

    budget_seconds = BUDGET_MIN * 60.0
    started = time.monotonic()
    rendered = 0
    times = []

    for index, frame in enumerate(missing):
        elapsed = time.monotonic() - started
        if rendered > 0:
            average = sum(times) / len(times)
            if MAX_FRAMES and rendered >= MAX_FRAMES:
                log(f"RL_MAX_FRAMES={MAX_FRAMES} reached; stopping cleanly.")
                break
            if BUDGET_MIN > 0 and elapsed + average > budget_seconds:
                log(
                    f"Time budget {BUDGET_MIN:.0f} min reached after {rendered} frame(s) "
                    f"({elapsed / 60:.1f} min). Stopping cleanly; re-run to continue."
                )
                break

        target = frame_path(frame)
        local = LOCAL_TMP / target.name
        local.unlink(missing_ok=True)
        scene.frame_set(frame)
        render.filepath = str(local)

        frame_started = time.monotonic()
        bpy.ops.render.render(write_still=True)
        seconds = time.monotonic() - frame_started

        if not valid_png(local):
            raise RuntimeError(f"Frame {frame} did not produce a complete PNG at {local}")

        part = target.with_name(target.name + ".part")
        shutil.copyfile(local, part)
        os.replace(part, target)
        local.unlink(missing_ok=True)
        if not valid_png(target):
            raise RuntimeError(f"Copy of frame {frame} to {target} is incomplete")

        rendered += 1
        times.append(seconds)
        average = sum(times) / len(times)
        remaining = len(missing) - index - 1
        log(
            f"frame {frame:04d}  {seconds:6.1f}s  avg {average:6.1f}s  "
            f"session {rendered}  left {remaining}  "
            f"projected {average * remaining / 3600:5.1f} GPU-h  cam {scene.camera.name}"
        )

    remaining_total = len(missing) - rendered
    done_overall = (
        len(frames) - remaining_total
        if FRAME_LIST
        else len([frame for frame in frames if valid_png(frame_path(frame))])
    )
    log(
        f"Session finished: rendered {rendered}, skipped {len(frames) - len(missing)}, "
        f"stored {done_overall}/{len(frames)} requested frame(s), still missing {remaining_total}"
    )
    if remaining_total == 0:
        log("ALL REQUESTED FRAMES COMPLETE")


if __name__ == "__main__":
    main()
