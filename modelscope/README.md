# Render 1080p30 di ModelScope GPU Environment

Satu perintah untuk merender `rainy_twilight_train_bridge_multicam_1080p30.blend` **apa adanya**:
1920×1080, **30 fps**, frame 1–900 (30 detik, 9 kamera), Cycles 192 sampel, adaptive 0.025,
OpenImageDenoise (albedo+normal, prefilter accurate), motion blur 0.35, AgX, compositor aktif.
Tidak ada pengaturan kualitas yang diturunkan; hanya format output yang dialihkan ke **PNG per frame**
supaya render bisa berhenti dan lanjut otomatis, lalu di-encode jadi MP4 H.264 30 fps di akhir.

## Cara pakai (di ModelScope Notebook GPU)

Buka terminal/Jupyter di environment GPU ModelScope, lalu:

```bash
git clone <URL-REPO-GITHUB-INI> twilight_train
cd twilight_train
bash modelscope/run_render_1080p30.sh
```

Selesai — script akan:

1. Memasang library sistem yang dibutuhkan + mengunduh **Blender 5.3.1** (sekali saja, ±350 MB; otomatis
   coba mirror resmi Blender lalu mirror Tsinghua/NJU kalau download.blender.org lambat).
2. Mengecek GPU NVIDIA (`nvidia-smi`) dan memakai backend **OptiX** (kalau RTX) atau **CUDA** (T4/A10/A100/V100).
3. Merender frame 1–900 sebagai PNG 1920×1080 ke `/mnt/workspace/rain_line/frames/` (folder persisten
   ModelScope; kalau `/mnt/workspace` tidak ada, dipakai `./render_out/`).
4. Otomatis lanjut kalau ada frame yang sudah lengkap; file `.part` yang belum selesai dirender ulang.
5. Setelah semua 900 frame valid, encode `output/rain_line_1080p30.mp4`
   (H.264 High, CRF 15, yuv420p BT.709, 30 fps, faststart, tanpa audio).

Kalau sesi notebook berhenti/terputus di tengah jalan, buka sesi baru, masuk ke folder repo, dan
jalankan **perintah yang sama** — render lanjut dari frame pertama yang belum ada, lalu encode otomatis.

## Opsi berguna

| Perintah / env | Fungsi |
| --- | --- |
| `bash modelscope/run_render_1080p30.sh --test` | Render 9 frame uji (1 per kamera: 45, 128, 221, 300, 420, 540, 638, 713, 825). Kualitas penuh dan **disimpan** — dipakai lagi saat render penuh. |
| `bash modelscope/run_render_1080p30.sh --encode-only` | Hanya encode MP4 dari frame yang sudah lengkap. |
| `RL_BUDGET_MIN=210 bash ...` | Berhenti rapi setelah N menit (default `0` = tanpa batas). Set ini kalau sesi ModelScope punya batas waktu. |
| `RL_MAX_FRAMES=20 bash ...` | Batasi jumlah frame yang dirender pada satu kali jalan. |
| `RL_WORKDIR=/mnt/workspace/rain_line` | Folder kerja untuk `frames/`, `output/`, `tools/`. |
| `RL_FRAME_LIST="221,420" bash ...` | Render frame tertentu saja. |
| `RL_FIRST=100 RL_LAST=200` | Rentang frame khusus (encode juga mengikuti rentang ini). |

## Perkiraan

- T4 16 GB: ±100–130 detik/frame → 900 frame ±25–33 T4-jam.
- A10 / L4 / A100 lebih cepat (kira-kira 1,5–3× T4).
- 900 PNG ±6–8 GB di `/mnt/workspace`; MP4 akhir ±100–250 MB.
- Log lengkap: `output/render_log.txt` (waktu tiap frame, rata-rata, sisa frame, proyeksi jam).

## Syarat environment

- Instance **GPU NVIDIA** (bukan CPU). Script menolak jalan tanpa GPU kecuali `RL_ALLOW_CPU=1`
  (tidak disarankan untuk 1080p/192 sampel).
- Koneksi internet untuk unduhan Blender/apt sekali di awal (setelah itu bisa offline).
- Jangan menutup tab/mematikan instance saat render berjalan; kalau terputus, cukup jalankan ulang.

## Kalau perlu menyiapkan ulang file .blend 30 fps

`rainy_twilight_train_bridge_multicam_1080p30.blend` dihasilkan dari sumber 24 fps dengan retiming
keyframe dan marker kamera ke timebase 30 fps (bukan sekadar mengganti fps pemutaran):

```bash
blender -b --factory-startup --threads 1 rainy_twilight_train_bridge_multicam.blend \
  --python-exit-code 1 --python prepare_1080p30.py
```

Laporan validasi: `proof/multicam_1080p30_preflight.json` (900 frame, 9 cut, error kurva maks < 0.001).
