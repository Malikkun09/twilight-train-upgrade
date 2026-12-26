#!/usr/bin/env bash
# Rain Line 1080p30 - one-command renderer for ModelScope GPU notebooks.
#
#   bash modelscope/run_render_1080p30.sh            # render all 900 frames + encode MP4
#   bash modelscope/run_render_1080p30.sh --test     # render 9 representative frames only
#   bash modelscope/run_render_1080p30.sh --encode-only
#
# The first run downloads Blender 5.3.1 (and ffmpeg if missing), then renders
# rainy_twilight_train_bridge_multicam_1080p30.blend as PNG frames into
# /mnt/workspace/rain_line/frames (or ./render_out when /mnt/workspace is absent).
# Every valid PNG is skipped on the next run, so if the notebook stops, just run
# the same command again: it resumes and encodes the MP4 once all frames exist.
#
# Useful env overrides:
#   RL_WORKDIR=/mnt/workspace/rain_line   frames + tools + output folder
#   RL_FRAMES=/path/frames                frame PNG folder
#   RL_OUT=/path/output                   log + MP4 folder
#   RL_BUDGET_MIN=0                       stop cleanly after N minutes (0 = no limit)
#   RL_MAX_FRAMES=0                       render at most N frames this run
#   RL_FRAME_LIST="221,420"               render only these frames
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="render"
case "${1:-}" in
  --test) MODE="test" ;;
  --encode-only) MODE="encode" ;;
  -h|--help)
    sed -n '2,25p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
    exit 0
    ;;
  "") ;;
  *) echo "Unknown option: $1 (use --test, --encode-only, or --help)" >&2; exit 2 ;;
esac

BLEND="${RL_BLEND:-$REPO_ROOT/rainy_twilight_train_bridge_multicam_1080p30.blend}"
[ -f "$BLEND" ] || { echo "ERROR: blend not found: $BLEND" >&2; exit 1; }

if [ -z "${RL_WORKDIR:-}" ]; then
  if [ -d /mnt/workspace ] && [ -w /mnt/workspace ]; then
    RL_WORKDIR="/mnt/workspace/rain_line"
  else
    RL_WORKDIR="$REPO_ROOT/render_out"
  fi
fi
FRAMES_DIR="${RL_FRAMES:-$RL_WORKDIR/frames}"
OUT_DIR="${RL_OUT:-$RL_WORKDIR/output}"
TOOLS_DIR="${RL_TOOLS:-$RL_WORKDIR/tools}"
BLENDER_VERSION="${RL_BLENDER_VERSION:-5.3.1}"
BLENDER="$TOOLS_DIR/blender-$BLENDER_VERSION-linux-x64/blender"
FPS="${RL_FPS:-30}"
FIRST="${RL_FIRST:-1}"
LAST="${RL_LAST:-900}"
OUT_MP4="$OUT_DIR/rain_line_1080p30.mp4"

mkdir -p "$FRAMES_DIR" "$OUT_DIR" "$TOOLS_DIR"

echo "== Rain Line render =="
echo "Blend   : $BLEND"
echo "Frames  : $FRAMES_DIR"
echo "Output  : $OUT_DIR"
echo "Disk    : $(df -h "$FRAMES_DIR" | awk 'NR==2 {print $4 " free of " $2}')"
echo

if command -v nvidia-smi >/dev/null 2>&1; then
  echo "GPU     : $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1)"
else
  echo "WARNING : nvidia-smi not found - is this a GPU instance?" >&2
fi

SUDO=""
if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then SUDO="sudo"; fi

ensure_packages() {
  command -v apt-get >/dev/null 2>&1 || { echo "WARNING: apt-get not found; skipping system packages."; return 0; }
  local pkgs=(wget curl ca-certificates xz-utils libgl1 libegl1 libxi6 libxrender1
              libxxf86vm1 libxfixes3 libxkbcommon0 libsm6 libice6 libgomp1)
  $SUDO apt-get update -qq >/dev/null 2>&1 || true
  if ! $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${pkgs[@]}" >/dev/null 2>&1; then
    echo "Some packages failed as a group; retrying one by one..."
    for pkg in "${pkgs[@]}"; do
      $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "$pkg" >/dev/null 2>&1 \
        || echo "WARNING: could not install $pkg (continuing)"
    done
  fi
}

ensure_blender() {
  if [ -x "$BLENDER" ] && "$BLENDER" --version 2>/dev/null | grep -q "Blender $BLENDER_VERSION"; then
    echo "Blender : $("$BLENDER" --version | head -1) (cached)"
    return 0
  fi
  local name="blender-$BLENDER_VERSION-linux-x64"
  local tarball="$TOOLS_DIR/$name.tar.xz"
  local urls=(
    "https://download.blender.org/release/Blender5.3/$name.tar.xz"
    "https://mirrors.tuna.tsinghua.edu.cn/blender/release/Blender5.3/$name.tar.xz"
    "https://mirror.nju.edu.cn/blender/release/Blender5.3/$name.tar.xz"
  )
  echo "Installing Blender $BLENDER_VERSION (first run only, ~350 MB)..."
  local ok=0
  for url in "${urls[@]}"; do
    echo "  trying $url"
    rm -f "$tarball.part"
    if command -v curl >/dev/null 2>&1; then
      if curl -fL --retry 3 --connect-timeout 20 --progress-bar -o "$tarball.part" "$url"; then
        mv "$tarball.part" "$tarball"; ok=1; break
      fi
    elif command -v wget >/dev/null 2>&1; then
      if wget -q --show-progress -T 30 -O "$tarball.part" "$url"; then
        mv "$tarball.part" "$tarball"; ok=1; break
      fi
    fi
  done
  if [ "$ok" -ne 1 ]; then
    echo "ERROR: could not download Blender $BLENDER_VERSION from any mirror." >&2
    exit 1
  fi
  tar -xf "$tarball" -C "$TOOLS_DIR"
  rm -f "$tarball"
  [ -x "$BLENDER" ] || { echo "ERROR: Blender binary missing after extract: $BLENDER" >&2; exit 1; }
  echo "Blender : $("$BLENDER" --version | head -1)"
}

FFMPEG=""
ensure_ffmpeg() {
  if command -v ffmpeg >/dev/null 2>&1; then FFMPEG="ffmpeg"; return 0; fi
  if command -v apt-get >/dev/null 2>&1; then
    $SUDO apt-get update -qq >/dev/null 2>&1 || true
    $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg >/dev/null 2>&1 || true
  fi
  if command -v ffmpeg >/dev/null 2>&1; then FFMPEG="ffmpeg"; return 0; fi
  echo "ffmpeg not found via apt; trying pip imageio-ffmpeg..."
  python3 -m pip install --quiet imageio-ffmpeg >/dev/null 2>&1 || true
  FFMPEG="$(python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())' 2>/dev/null || true)"
  if [ -z "$FFMPEG" ] || [ ! -x "$FFMPEG" ]; then
    echo "ERROR: ffmpeg unavailable; install it before encoding." >&2
    exit 1
  fi
}

count_missing_frames() {
  python3 - "$FRAMES_DIR" "$FIRST" "$LAST" <<'PY'
import pathlib, sys
folder = pathlib.Path(sys.argv[1]); first = int(sys.argv[2]); last = int(sys.argv[3])
missing = 0
for i in range(first, last + 1):
    p = folder / f"frame_{i:04d}.png"
    try:
        if p.stat().st_size < 1024:
            raise OSError
        with open(p, "rb") as fh:
            head = fh.read(24); fh.seek(-12, 2); tail = fh.read(12)
        if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
            raise OSError
        if (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")) != (1920, 1080) or b"IEND" not in tail:
            raise OSError
    except OSError:
        missing += 1
print(missing)
PY
}

encode_mp4() {
  local missing
  missing="$(count_missing_frames)"
  if [ "$missing" -ne 0 ]; then
    echo
    echo "Belum lengkap: $missing frame dari $FIRST-$LAST belum ada/valid."
    echo "Jalankan ulang perintah yang sama untuk melanjutkan; MP4 di-encode otomatis setelah semua frame selesai."
    return 0
  fi
  ensure_ffmpeg
  local total=$((LAST - FIRST + 1))
  echo
  echo "Encoding $total frame -> $OUT_MP4 (H.264 High, CRF 15, BT.709, ${FPS} fps)..."
  "$FFMPEG" -y -hide_banner -loglevel warning -stats \
    -framerate "$FPS" -start_number "$FIRST" -i "$FRAMES_DIR/frame_%04d.png" \
    -frames:v "$total" \
    -vf "scale=out_color_matrix=bt709,format=yuv420p" \
    -c:v libx264 -preset slow -crf 15 -profile:v high -level 4.1 -g "$FPS" \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -movflags +faststart -an "$OUT_MP4"
  echo
  echo "SELESAI: $OUT_MP4 ($(du -h "$OUT_MP4" | cut -f1))"
  echo "Master PNG : $FRAMES_DIR"
  echo "Log        : $OUT_DIR/render_log.txt"
}

if [ "$MODE" = "encode" ]; then
  encode_mp4
  exit 0
fi

ensure_packages
ensure_blender
echo

export RL_BLEND="$BLEND" RL_FRAMES="$FRAMES_DIR" RL_OUT="$OUT_DIR"
export RL_FPS="$FPS" RL_FIRST="$FIRST" RL_LAST="$LAST"

if [ "$MODE" = "test" ]; then
  # One representative frame per camera (CAM_Hero 45 ... CAM_Skyline 825, hero 221 included).
  export RL_FRAME_LIST="${RL_FRAME_LIST:-45,128,221,300,420,540,638,713,825}"
  echo "TEST MODE: rendering 9 frames (1 per camera, hero 221 included) at final quality; they are kept for the full render"
fi

"$BLENDER" -b "$BLEND" --python-exit-code 1 --python "$REPO_ROOT/modelscope/rain_line_render.py"

if [ "$MODE" = "test" ]; then
  echo
  echo "Test frames tersimpan di: $FRAMES_DIR"
  exit 0
fi

encode_mp4
