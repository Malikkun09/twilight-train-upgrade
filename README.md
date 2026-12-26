# 雨線 / The Rain Line

## Film multikamera — 30 detik

Tonton `proof/multicam_SOLID.mp4` atau buka `proof/multicam_frames_SOLID.png` untuk melihat sembilan sudut. Pratinjau **Workbench SOLID** 768 × 324 ini memperlihatkan gerak dan komposisi, bukan hasil pencahayaan Cycles. Kaca di depan kamera, volume, sebagian hujan, ballast jauh dan bevel berat disederhanakan pada pratinjau. Sorotan, pantulan, fokus optik, motion blur dan kabut final belum diuji di cloud.

Buka `rainy_twilight_train_bridge_multicam.blend`, tetap di **SOLID**, lalu tekan `Space` mulai dari frame 1. Gunakan `Numpad 0` bila belum di tampilan kamera. Sembilan kamera terikat ke marker Timeline; tidak perlu memilih kamera atau menjalankan skrip untuk memutar adegan. Keempat gerbong terus melaju 7,5 m/s (27 km/jam) tanpa mengulang posisi saat berpindah kamera.

| Waktu mulai | Frame | Kamera | Aksi |
| --- | --- | --- | --- |
| 00:00 | 1–72 | `CAM_Hero` | Lampu depan mendekat, hidung kereta keluar dari Kurose |
| 00:03 | 73–132 | `CAM_Driver` | Dari kursi masinis, melewati wiper dan panel instrumen |
| 00:05,5 | 133–192 | `CAM_Flyby` | Tracking serong di atas viaduk, komposisi hero di frame 177 |
| 00:08 | 193–288 | `CAM_Saloon` | Menyusuri lorong gerbong 02, lalu menoleh ke kota |
| 00:12 | 289–384 | `CAM_Kissa` | Fokus berpindah dari cangkir kopi ke kereta di balik jendela lantai delapan |
| 00:16 | 385–480 | `CAM_Underpass` | Dari kendaraan di jalan, kamera mendongak ke jembatan |
| 00:20 | 481–540 | `CAM_Bogie` | Mengikuti roda gerbong terakhir dari dekat rel |
| 00:22,5 | 541–600 | `CAM_Departure` | Lampu merah belakang menjauh ke arah Minato |
| 00:25 | 601–720 | `CAM_Skyline` | Kamera naik hingga 69 m sambil melebar di atas kota |

`proof/multicam_preflight.json` memuat hasil pemeriksaan perpindahan kamera, posisi kereta, roda dan pantograf pada 720 frame. Pengecekan tambahan mencakup jarak lensa ke set terdekat pada lima sudut, bidang pandang kabin depan pada dua shot eksterior, serta posisi penanda ekor pada dua shot penutup. Kaca dan tirai hujan yang disembunyikan dari viewport tetap aktif untuk render farm.

## Versi awal — 8 detik

Buka `proof/CAM_Hero_animation_SOLID.mp4` untuk menonton gerak kamera dan kereta selama **8 detik**. Ini pratinjau Workbench 768 × 324, bukan hasil pencahayaan Cycles. Volume, sebagian geometri di luar shot, dan bevel berat tidak ditampilkan pada pratinjau. Lihat juga `proof/animation_frames_SOLID.png`.

Untuk menyunting animasi, buka `rainy_twilight_train_bridge_animated.blend` di Blender 5.3.1. Tetap di `SOLID`, gunakan `Numpad 0` jika belum berada di kamera, lalu tekan `Space` di Timeline. Rentang **1–192 pada 24 fps** berisi satu gerakan kamera kontinu. Frame 37: keluar portal; 85: melewati sinyal K17; 177: komposisi hero. Orientasi final dibalik di compositor, termasuk pada MP4 pratinjau.

Kereta, putaran roda, pantograf, wiper, lalu lintas, lampu suar, hujan, dan percikan menggunakan animasi bawaan Blender tanpa skrip saat playback. `proof/animation_preflight.json` mencatat pemeriksaan kontak roda dan pantograf serta framing 192 frame. Terowongan animasi diperpanjang sampai Y = −114,5 m agar gerbong belakang tidak menembus dinding saat shot dimulai.

## Still

`rainy_twilight_train_bridge.blend` tetap terpisah untuk **frame 2**. Kamera utama `CAM_Hero`, 50 mm, f/3.5, tujuh bilah. Timeline 1–3 pada file still menyediakan gerak di sekitar shutter, bukan instruksi untuk merender tiga gambar.

## Pemeriksaan lokal

- Buka `proof/CAM_Hero_SOLID.png` untuk komposisi setelah compositor. Ini **Workbench SOLID**, bukan gambaran pencahayaan Cycles. Material kaca dan hujan tidak transparan seperti hasil akhir, volume tidak tampak, dan warna lampu serta pantulan belum diuji di farm.
- Karena posisi kamera di X negatif menghadap balik ke arah −Y, compositor membalik gambar secara horizontal agar terowongan berada di kiri. Huruf dan nomor sudah dikompensasi. Tampilan kamera mentah di viewport tampak terbalik; jangan matikan compositor saat mencetak gambar.
- Tetap di `SOLID` dan jangan tekan F12. File final telah disetel ke Cycles GPU untuk cloud. Pratinjau warna EEVEE kecil dihentikan batas memori proses, bukan disimpan sebagai render akhir.
- `proof/preflight.json` dan blok teks `RenderBoy • preflight.json` di Blender memuat pengaturan, pemeriksaan jalur, jumlah objek, serta status dependensi. Tiga font tertanam. Material, cuaca, serta cahaya dibuat dengan node dan geometri; tidak ada cache simulasi eksternal.

## Rebuild

Jalankan dari folder proyek di proses **background** terpisah. `build.py` mulai dari scene kosong, memanggil modul berurutan, memeriksa celah mekanis, menjalankan `pack_all()` dan menyimpan hasil. Tidak ada perintah untuk merender atau mengunggah. Cadangkan suntingan manual atau ubah `MULTICAM_BLEND_PATH`, `ANIMATION_BLEND_PATH` atau `OUTPUT_BLEND_PATH` di `config.py` sebelum menjalankan ulang. Rebuild tidak mengimpor suntingan manual dari file `.blend`.

Film multikamera (menulis `_multicam.blend` dan laporan terpisah, tidak menimpa animasi pendek atau still):

```sh
blender --background --factory-startup --threads 1 --python-exit-code 1 --python build.py -- --multicam
```

Animasi (menulis file `_animated.blend` saja):

```sh
blender --background --factory-startup --threads 1 --python-exit-code 1 --python build.py -- --animation
```

Still:

```sh
blender --background --factory-startup --threads 2 --python-exit-code 1 --python build.py
```

Untuk berhenti di checkpoint, tambahkan misalnya `-- --stage 2`. Tahap 1–4 memakai Workbench dan menimpa `proof/workprint.blend`, bukan file final. Tahap 5 adalah default.

| Tahap | Modul | Isi |
| --- | --- | --- |
| 1 | `01_scene_setup.py` | Skala, collection, kamera, blockout |
| 2 | `02_mountain_tunnel.py`, `03_bridge_tracks.py`, `04_hero_train.py` | Terowongan, viaduk, empat gerbong dan validasi frame 1–3 |
| 3 | `05_city_skyline_props.py` | Distrik, bangunan, lalu lintas, sinyal |
| 3a | `multicam_sets.py`, `coach_detail.py` | Khusus `--multicam`: meja masinis, gerbong, ekor, kedai kopi, jalan bawah |
| 4 | `06_shaders_materials.py`, `07_lighting_rain_fx.py` | PBR basah, cahaya, kabut dan hujan |
| 4a | `09_animation.py`, `keyframes.py`, `multicam.py` | Gerak, sapuan wiper, lensa, marker, perpindahan fokus dan validasi |
| 5 | `08_camera_compositor_renderboy.py` | AgX, compositor, Cycles GPU dan preflight |

`config.py` berisi koordinat, seed, lensa, dan parameter jalur. Untuk membangun kembali tipografi yang sama di komputer lain, sesuaikan tiga jalur font dalam `geometry.py` (`typeface`). File `.blend` jadi tidak bergantung pada instalasi font tersebut.

### Mengulang pratinjau multikamera

Gunakan proses terpisah. `-E BLENDER_WORKBENCH` dan `--python-exit-code 1` **wajib** mendahului skrip dan `-a`. `preview_solid.py` menolak engine lain dan tidak menyimpan perubahan ke `.blend`. Berkas PNG per frame berada di folder sementara yang dibuat perintah pertama. FFmpeg membaliknya sekali untuk menyamai orientasi compositor.

```sh
frames=$(mktemp -d "$PWD/proof/.multicam.XXXXXXXX")
blender -b --factory-startup --threads 1 --gpu-backend opengl rainy_twilight_train_bridge_multicam.blend -E BLENDER_WORKBENCH --python-exit-code 1 --python preview_solid.py -o "$frames/shot_####" -a &&
ffmpeg -framerate 24 -start_number 1 -i "$frames/shot_%04d.png" -vf 'hflip,scale=out_color_matrix=bt709,format=yuv420p' -c:v libx264 -threads 2 -crf 15 -an -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart proof/multicam_SOLID.mp4
```

## RenderBoy

### Film penuh — 1080p / 60 fps

Gunakan `rainy_twilight_train_bridge_multicam_1080p60.blend` untuk job **1920 × 1080 (16:9), 60 fps, frame 1–1800**. Durasi tetap 30 detik dengan sembilan sudut, MP4 H.264, dan Cycles GPU. Keyframe dan marker kamera dipindah ke timebase baru, bukan sekadar menaikkan fps pemutaran atau menggandakan frame. File sumber 24 fps tetap terpisah. `proof/multicam_1080p60_preflight.json` mencatat pemeriksaan timing pada seluruh frame.

Untuk menyiapkan ulang salinan RenderBoy dari file sumber 24 fps, tanpa merender atau mengunggahnya:

```sh
blender -b --factory-startup --threads 1 rainy_twilight_train_bridge_multicam.blend --python-exit-code 1 --python prepare_1080p60.py
```

### Film penuh — 1080p / 30 fps (ModelScope GPU)

`rainy_twilight_train_bridge_multicam_1080p30.blend` adalah versi 30 fps dari film yang sama:
**1920 × 1080, 30 fps, frame 1–900**, 9 kamera, 30 detik. Keyframe, marker kamera, dan ritme gerak
diretimer ke timebase 30 fps (bukan sekadar mengganti fps pemutaran); validasi ada di
`proof/multicam_1080p30_preflight.json` (hero frame 221, error kurva maks < 0.001).

Di ModelScope Notebook GPU cukup jalankan satu perintah (memasang Blender 5.3.1 + ffmpeg, merender PNG
per frame dengan auto-resume, lalu encode MP4 H.264 30 fps):

```sh
bash modelscope/run_render_1080p30.sh
```

Opsi `--test` (9 frame uji), `--encode-only`, `RL_BUDGET_MIN`, `RL_FRAMES`, dan detail lain ada di
`modelscope/README.md`. Untuk menyiapkan ulang file 30 fps dari sumber 24 fps:

```sh
blender -b --factory-startup --threads 1 rainy_twilight_train_bridge_multicam.blend --python-exit-code 1 --python prepare_1080p30.py
```

### Versi sumber — 2560 × 1080

Ketiga versi sumber memakai Cycles GPU, OpenImageDenoise, dan motion blur dengan shutter 0.35.

- Film multikamera: `frames="1-720"`, 24 fps, MP4 H.264 tanpa audio, 192 sampel maksimum, adaptive 0.025. Pilihan uji satu frame per sudut: `frames="37,77,177,235,326,444,497,580,694"`.
- Animasi awal: `frames="1-192"`, MP4 H.264 tanpa audio, 192 sampel maksimum, adaptive 0.025. Untuk uji beberapa titik, pilih `frames="1,37,85,177"`.
- Still: `frames="2"`, PNG RGBA 16-bit, 512 sampel maksimum, adaptive 0.015.

Konfirmasikan frame, jumlah GPU, dan `max_spend_usd` sebelum memulai job. Tidak ada job berbayar yang dikirim oleh skrip.
