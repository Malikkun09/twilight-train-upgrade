# Render 1080p60 di Google Colab (T4, gratis, kualitas penuh)

Paket ini merender `rainy_twilight_train_bridge_multicam_1080p60.blend` **apa adanya**:
1920×1080, 60 fps, frame 1–1800 (30 detik, 9 kamera), Cycles 192 sampel, adaptive 0.025,
OIDN (albedo+normal, prefilter accurate), motion blur 0.35, AgX, compositor aktif.
Yang diubah hanya output-nya: dari movie langsung menjadi **PNG per frame** supaya render
bisa berhenti dan lanjut otomatis antar sesi Colab. Encode MP4 H.264 dilakukan di akhir.

## Isi folder

- `RainLine_1080p60_Colab.ipynb` — notebook Colab siap pakai (semua langkah ada di dalam).
- `rain_line_colab_render.py` — skrip render yang ditulis notebook ke `/content` (auto-resume,
  validasi PNG 1920×1080, salin atomik ke Drive, log ke `render_log.txt`).
- `README.md` — panduan ini.

## Langkah singkat

1. Buka [Google Colab](https://colab.research.google.com) → **File → Upload notebook** →
   pilih `RainLine_1080p60_Colab.ipynb`.
2. **Runtime → Change runtime type → T4 GPU**.
3. Upload `rainy_twilight_train_bridge_multicam_1080p60.blend` ke Google Drive:
   `MyDrive/rain_line/rainy_twilight_train_bridge_multicam_1080p60.blend`
4. Sisakan ruang Drive **±6–8 GB** (1800 PNG × ±2–4 MB; Drive gratis 15 GB).
5. Jalankan sel berurutan:
   1. Mount Drive
   2. Konfigurasi path
   3. Tulis skrip render
   4. Install Blender 5.3.1 + ffmpeg (±1–2 menit per sesi)
   5. **Tes 9 frame** (satu frame tengah per kamera: 91, 255, 441, 600, 840, 1080, 1275, 1425, 1650;
      ±15–25 menit di T4; frame ini final dan tidak terbuang)
   6. **Render utama** — berjalan sampai semua frame selesai atau ±205 menit (berhenti rapi
      sebelum limit ±4 jam Colab)
   7. **Encode MP4** — jalankan setelah log menulis `ALL REQUESTED FRAMES COMPLETE`
6. Kalau sesi habis/terputus: buka sesi baru, jalankan ulang sel 1 → 2 → 3 → 4 → 6.
   Frame yang sudah lengkap otomatis dilewati; file `.part` yang belum selesai dirender ulang.

## Perkiraan waktu

| Tahap | Perkiraan di 1× T4 |
|---|---|
| Tes 9 frame | ±15–25 menit |
| 1 frame (rata-rata 1800 frame) | ±100–130 detik |
| Total 1800 frame | **±50–65 T4-jam** → ±12–16 sesi @4 jam |

Kuota gratis Colab bisa membatasi jam GPU per hari, jadi total kalender bisa beberapa hari.
Gunakan satu akun sendiri; beberapa akun paralel untuk menembus limit melanggar ketentuan Colab.

## Hasil di Drive

```
MyDrive/rain_line/
├── rainy_twilight_train_bridge_multicam_1080p60.blend
├── frames/frame_0001.png … frame_1800.png      (master PNG 8-bit RGB)
├── output/rain_line_1080p60.mp4                (H.264 High, CRF 15, BT.709, 60 fps)
└── render_log.txt                               (log tiap frame & sesi)
```

## Catatan

- Jangan menurunkan sampel/resolusi kalau kualitas penuh yang diinginkan; waktu tempuh lebih lama
  adalah satu-satunya kompromi di jalur gratis ini.
- `RL_BUDGET_MIN` (default 205 menit) bisa diubah di sel 2 kalau ingin sesi lebih pendek/panjang
  (jangan melewati ±230 menit agar aman dari limit Colab).
- Job RenderBoy lama (`job_VRx2tvHGuft2JxLcNBbU`) sudah di-cancel dengan 18 frame tersimpan dan
  sisa kredit $4.64; tidak dipakai oleh paket Colab ini.
