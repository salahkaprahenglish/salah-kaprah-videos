# Insights channel Pejuang NIP (CPNS)

Channel YouTube "Pejuang NIP" (@sipejuangnip), dulu Salah Kaprah English; IG & TikTok akun yang sama (Kev sedang ganti nama/username). Diganti ke konten CPNS pada 2026-12-03. File ini dibaca tugas produksi harian dan diperbarui tugas evaluasi harian. Arsip channel bahasa Inggris: insights.md / topics.md (jangan dipakai lagi).

## Target utama
YPP tier pertama: 500 subscriber + 3 juta views Shorts publik dalam 90 hari ATAU 3.000 jam tonton publik dalam 12 bulan (video panjang membantu jam tonton). Lanjut ke YPP penuh (1.000 subscriber + 4.000 jam tonton atau 10 juta views Shorts/90 hari).

## Momentum CPNS 2026 (sumber berita yang mengutip BKN/KemenPANRB; jadwal setelah pendaftaran bisa berubah)
- 154.052 formasi CPNS. Pendaftaran SSCASN 27 Nov s.d. 21 Des 2026.
- Hasil administrasi 5-8 Jan 2027; sanggah 9-13 Jan; SKD 2-21 Feb 2027; hasil SKD 1-7 Mar; SKB CAT 30 Mar-6 Apr (non-CAT 3-12 Apr); hasil akhir 15-20 Apr; NIP rencana mulai 1 Jun 2027.
- Fokus konten: s.d. 21 Des = pilih instansi, gaji/tukin, persaingan, cara daftar. 22 Des s.d. Feb = latihan SKD (TIU, TWK, sedikit TKP) + persiapan ujian. Mar-Jun = SKB, hasil, pemberkasan, NIP. Setelah itu PPPK & sekolah kedinasan.

## Fakta terverifikasi (boleh dipakai tanpa cek ulang; selain ini WAJIB cek sumber)
- Gaji pokok PNS: PP 5/2024 (belum naik di 2025-2026). III/a terendah Rp2.785.700.
- CPNS terima 80% gaji pokok: PP 7/1977 Pasal 5 ayat (1). III/a CPNS = Rp2.228.560.
- Kemenkum: Perpres 28/2025, Permenkum 39/2025; tukin kelas 7 Rp3.915.950, kelas 8 Rp4.595.150; CPNS dapat 80% tukin (Pasal 6). Kelas 7 contoh Penelaah Teknis Kebijakan; kelas 8 contoh Penyuluh Hukum Ahli Pertama.
- CPNS 2024 per 6 Sep 2024 (detikFinance): Kemenkumham 490.442 pelamar / 9.070 formasi; Kemenag 209.241 / 20.772; Kemenkes 94.155 / 8.607; Kejaksaan 76.204 / 9.694; Kominfo 72.696 / 4.215.
- Pemda memakai TPP (bukan tukin), besarnya beda tiap daerah.
- Passing grade SKD CPNS 2026 formasi umum (KepmenPANRB 674/2026; CNBC Indonesia 26 & 28 Nov 2026): TWK ≥65, TIU ≥80, TKP ≥166. Soal: TWK 30, TIU 35, TKP 45 (110 soal). Skor maks TWK 150, TIU 175, TKP 225 = 550. Turunan: TWK/TIU 5 poin per soal benar, jadi minimal ±13 soal TWK dan 16 soal TIU benar (sebut "kalau semua poin dari soal benar"). Formasi khusus punya ambang lain: cek dokumen sebelum dipakai.

## Rekomendasi aktif
- THUMBNAIL video panjang (skill social-media-skills:thumbnail-design): isi field "thumbnail" di spec ({"top": 1-3 kata, "big": angka/kata kunci ≤ 9 karakter, "icon"}), render `python3 -I tools/make_thumbnail.py spec out-thumb.jpg`, commit, lalu kirim di createScheduledPost sebagai "videoThumbnailUrl" (URL raw). Verifikasi fitur lanjutan YouTube Kev sedang ditinjau (diajukan 4 Des); kalau Metricool menolak dengan VIDEO_THUMBNAIL_NOT_APPLICABLE, jadwalkan ulang tanpa field itu dan laporkan.
- SKILL tambahan yang dipakai produksi: social-media-skills:idea-generation-and-ideation (cari topik), social-media-skills:interactive-content (kuis/"tim mana" yang memancing komentar), social-media-skills:infographic-and-data-viz (tabel/grafik yang jujur), social-media-skills:trend-jacking dan social-media-skills:seasonal-and-moment-marketing (momen CPNS: penutupan daftar 21 Des, pengumuman administrasi, SKD).
- RENDER: pakai template Remotion `python3 -I tools/render_video.py spec.json out.mp4` (mulai 5 Des; animasi per kata, subtitle karaoke sinkron suara, angka berputar + confetti, tabel/grafik ber-pegas). make_short.py hanya cadangan kalau Remotion gagal. Video panjang ±6 menit butuh ±45 menit render (2 CPU): render video panjang duluan di background, sambil mengerjakan Short. File di atas 100 MB ditolak GitHub (render_video.py sudah mengompres).
- ANIMASI (permintaan Kev 4 Des, tool sudah mendukung): tiap scene pakai "icon" (stiker Twemoji, nama di assets/emoji/index.json, pilih yang sesuai isi: uang, kalkulator, kalender, kaget, orang_banyak, target, dst.; jangan ikon yang sama di dua scene berturutan). Angka total/hasil utama di scene 2+ pakai count-up (blok ke-5 {"count": true}). Hook scene 1 tetap terbaca di frame 0 (jangan count-up di scene 1). Deskripsi/caption tiap video yang memakai ikon WAJIB memuat "Ikon: Twemoji (CC-BY 4.0)".
- PRIORITAS (permintaan Kev 4 Des): seri CEK GAJI #N (tag di layar; dulu disebut GAJI FORMASI) = gaji satu formasi/jabatan spesifik yang dibuka di CPNS 2026 (mis. "Gaji Penyuluh Hukum Ahli Pertama Kemenkum", "Gaji Pemeriksa Ahli Pertama BPK", "Gaji Pranata Komputer"). Isi: jabatan + instansi + syarat pendidikan → golongan awal → gaji pokok 80% (PP 5/2024) + tukin 80% sesuai kelas jabatan → total ±. Kelas jabatan WAJIB dari peraturan kelas jabatan/tukin instansi itu (Permen/Perpres, peraturan.go.id/jdih) dan formasinya WAJIB benar-benar dibuka di CPNS 2026 (pengumuman instansi/media besar). Kalau kelas jabatan atau aturan tukin CPNS instansi itu tidak bisa dikonfirmasi, pilih formasi lain. Tabel rincian di layar, sumber di layar + caption. Ambil ide formasi dari komentar penonton bila ada. Minimal 2 Short CEK GAJI per hari, menggantikan sebagian kuota GAJI & TUKIN. JUDUL (YouTube/TikTok) WAJIB memuat kata yang diketik orang: "Gaji <nama jabatan> <instansi> CPNS 2026" di awal judul (mis. "Gaji Penyuluh Hukum Kemenkum CPNS 2026 berapa? #shorts"), caption kalimat pertama sama, tags berisi "gaji <jabatan>", "gaji <instansi>", "formasi <jabatan> cpns 2026". Nama seri tidak masuk judul.
- Perbanyak seri GAJI & TUKIN per instansi (C01 "Gaji CPNS S1 sebulan berapa?" juara di YouTube dan IG: 1.637 views IG vs 164-467 Short lain). Tiap video satu instansi besar dengan hitungan gaji pokok 80% + tukin 80% kelas jabatan Ahli Pertama, sumber Perpres/Permen tukin instansi itu (cek dulu, tulis sumbernya di caption). Ini juga menjawab ajakan "tulis instansi incaranmu" di C01/L01.
- Short yang menjelaskan konsep tanpa angka besar (C02 "kenapa gaji beda") lemah di IG (164 views, skip 66%) TAPI nomor 2 di YouTube (644 views). Topik gaji (angka maupun konsep) menang di YouTube; Short data persaingan/jadwal (C03, C04) hampir tidak didistribusikan YouTube (2-3 views). Utamakan topik gaji/tukin; tetap taruh satu angka konkret di scene 1.
- Mulai sisipkan pemanasan SKD sebelum 22 Des: passing grade 2026 (TWK 65, TIU 80, TKP 166) dan "minimal berapa soal benar" (lihat Fakta terverifikasi). Paling lambat 1 Short/hari soal SKD mulai 8 Des.
- Hook scene 1 maksimal ±8 kata, angka/kata kunci paling besar, terlihat dari frame 0 (sudah default tool). Skip rate IG 3 detik pertama ±60%: kurangi teks kecil di scene 1, pakai maksimal 3 blok.
- Konversi subscriber masih masalah utama (YouTube 4 subscriber). Scene terakhir Short: ajakan subscribe dengan janji lanjutan konkret ("Subscribe, besok gaji Kemenkeu") bergantian dengan kuis A/B; komentar pertama arahkan ke video panjang terkait. Short maks ±28 detik.
- Caption: kalimat pertama memuat kata kunci yang dicari (gaji cpns 2026, formasi cpns, passing grade skd, latihan soal tiu) + 4-5 hashtag niche (#cpns2026 #infocpns + topik). Tanpa #fyp/#viral. Tabel/grafik batang di tiap video yang membandingkan angka.

## Konfigurasi aktif
- slots: 12:00 short, 14:00 short, 16:00 short, 18:00 panjang, 20:00 short, 21:30 short (WIB). (Diubah 4 Des: slot 23:30 dihapus, C04 jam 23:30 cuma 6 views IG dalam ±7 jam; slot siang ditambah karena C01 jam 12:25 terbaik.)
- per_hari: 6 (5 Short + 1 video panjang). Alasan: subscriber baru 4, video panjang belum punya penonton browse; Shorts yang didorong algoritma dan jadi sumber subscriber. Video panjang 1/hari tetap untuk jam tonton. Batas keras: maks 6/hari, slot 08:00-23:59 WIB, jarak ≥ 90 menit.
- campuran seri Short per hari (s.d. 21 Des): 2 CEK GAJI (gaji per jabatan/formasi, lihat Rekomendasi), 1 GAJI & TUKIN (per instansi/konsep), 1 PILIH INSTANSI (persaingan/formasi), 1 ROAD TO NIP (daftar/jadwal/syarat), 1 bebas (mulai 8 Des: pemanasan SKD). Jangan dua Short seri sama berturutan; variasikan tema warna dan bentuk visual (tabel, grafik batang, teks).
- platform: Short → YouTube + Instagram + TikTok; video panjang → YouTube saja (type "video").
- suara: voice_mode "id_edge" (Ardi, rate +12%, pitch +4Hz), music true.
- seri Short: CEK GAJI #N (mulai 5 Des), GAJI & TUKIN #N, PILIH INSTANSI #N, ROAD TO NIP #N, LATIHAN SKD #N (mulai ±22 Des; pemanasan boleh dari 8 Des). Video panjang: tag "GAJI CPNS 2026", "ROAD TO NIP", "LATIHAN SKD", dst.
- tes_aktif: HOOK-1 (mulai 4 Des). Variabel: bentuk teks hook scene 1. Kontrol = pernyataan angka/klaim ("5 instansi paling diserbu pelamar", "1 kursi direbut 54 orang"). Varian = pertanyaan yang jawabannya angka ("Gaji CPNS Kemenkeu sebulan berapa?", "TIU minimal berapa soal benar?"). Semua lain sama (durasi ±25-28 dtk, tema, musik, CTA). Selang-seling kontrol/varian, 3 Short masing-masing pada 4-5 Des; tandai di topics-cpns.md kolom topik dengan [HOOK-1 kontrol] / [HOOK-1 varian]. Evaluasi 7 Des pada umur ±24 jam: skip rate & rata-rata tonton IG (Metricool) dan stayed-to-watch YouTube (screenshot). Menang kalau skip rate lebih rendah ≥5 poin atau rata-rata tonton ≥15% lebih lama.

## Log evaluasi

### 2026-12-04 09:45 (sumber: screenshot YouTube Studio dari Kev)
- C01 "Gaji CPNS S1 sebulan berapa?" (umur ±21 jam): 1,8K views, watch time 8,0 jam (±16 detik per view, ±42% dari 38 dtk), stayed to watch 61,6% (naik dari 55,2%; masuk "bagus"), 9 likes, 0 subscriber. 60 menit terakhir tinggal 15 views (11 Shorts feed, 4 YouTube search): dorongan feed sudah melambat, pencarian mulai masuk.
- Temuan: retensi dan hook bagus; masalah terbesar tetap konversi subscriber (0 dari 1,8K views). Kata kunci "gaji CPNS" mulai mendatangkan penonton dari pencarian, jadi judul berkata kunci layak dipertahankan.
- Diterapkan: rekomendasi konversi diperkuat (lihat butir subscribe).

### 2026-12-04 07:54 (sumber: screenshot YouTube Studio Content > Shorts dari Kev; Metricool belum punya data YouTube)
- YouTube Short CPNS: C01 gaji S1 1.688 views; C02 kenapa gaji beda 644; C05 top 5 pelamar 122; C04 pendaftaran tutup (23:30) 3; C03 rebutan kursi (20:00) 2. Komentar 1 per video = komentar pertama dari Metricool (kuis kita sendiri), belum ada komentar penonton. Short Inggris lama: I'm agree 1.061, I'm boring 689, have ever been 9.
- Temuan: dua Short gaji (C01, C02) = 98% views YouTube CPNS. C03 dan C04 praktis tidak didistribusikan YouTube setelah 8-12 jam, padahal C03 dapat 367 views di IG. Beda platform: C02 terlemah di IG tapi kedua di YouTube. Kemungkinan YouTube menilai topik gaji paling relevan untuk penonton awal channel; data persaingan/jadwal kalah. Belum kesimpulan (< 3 video per kelompok).
- Diterapkan: rekomendasi Short konsep diperhalus (gaji menang di YouTube, angka/konsep sama-sama jalan). Konfigurasi dari evaluasi 06:45 tetap.

### 2026-12-04 06:45 (evaluasi harian otomatis; sumber Metricool)
- Data: YouTube per-video dan trafik KOSONG di Metricool (belum sinkron); subscriber YouTube 2 (2 Des) → 4 (3 Des). TikTok: Metricool hanya menarik 1 post lama, Short CPNS tidak masuk (akun di Metricool masih @salah.kaprah.engl), follower 0. Instagram lengkap.
- Instagram (umur 7-18 jam): C01 gaji S1 1.637 views, rata-rata tonton 13,5 dtk (36% dari 37 dtk), skip 59%, 20 like, 7 share. C05 top 5 pelamar 467 views, 9,4 dtk (34%), skip 62%. C03 rebutan kursi 367 views, 9,5 dtk (32%), skip 60%, share 0,54/100. Terlemah: C02 kenapa gaji beda 164 views, 6,7 dtk (24%), skip 66%, 0 share; C04 pendaftaran tutup (23:30) 6 views dalam ±7 jam. Follower IG 15 (2 Des), total views Reels 3 Des 2.641.
- Short Inggris lama (dicatat terpisah): I'm boring 1.555, I'm agree 1.405, have ever been 676 views IG.
- Temuan (< 3 video per kelompok, belum kesimpulan): topik gaji konkret paling kuat di 2 platform; konsep tanpa angka paling lemah; jam 23:30 lambat start. Skip 3 detik IG ±60% di semua Short.
- Diterapkan: seri baru GAJI & TUKIN diprioritaskan, campuran 5 Short + 1 panjang, slot 23:30 → 12:00 dan 22:00 panjang → 21:30 Short, pemanasan SKD mulai 8 Des, fakta passing grade 2026 ditambahkan, tes HOOK-1 (pertanyaan vs pernyataan) dimulai. Tool tidak diubah (belum ada data yang menunjuk masalah visual).

### 2026-12-03 16:08 (sumber: screenshot YouTube Studio dari Kev)
- C01 "Gaji CPNS S1 sebulan berapa?" (umur ±3 jam 45 menit): 1,0K views (388 dalam 60 menit terakhir, 387 dari Shorts feed), watch time 4,2 jam (±15 detik per view, ±40% dari 38 detik), stayed to watch 55,2%, 4 likes, 0 subscriber.
- Temuan: tembus 1K views ±3x lebih cepat dari Short Inggris terbaik (#02 butuh ±10 jam). Stayed to watch naik 43,6% → 55,2% (lumayan, mendekati bagus). Masalah utama sekarang konversi: 0 subscriber dari 1K views (< 1 per 1.000 = rendah).
- Diterapkan: rekomendasi ajakan subscribe yang punya alasan jelas di scene terakhir (mis. "Subscribe, besok kita hitung gaji instansi lain") dan komentar pertama mengarah ke video panjang/seri berikutnya.

### 2026-12-03 13:43 (sumber: screenshot YouTube Studio dari Kev)
- C01 "Gaji CPNS S1 sebulan berapa?" (Short 38 detik, suara Ardi, umur ±78 menit): 188 views, 183 dari Shorts feed, stayed to watch 43,6% (swiped 56,4%), watch time 0,6 jam (±11,5 detik per view, ±30% durasi), 1 like, 0 subscriber. Mulai naik ±50 menit setelah tayang.
- Temuan: video CPNS pertama langsung didorong Shorts feed walau channel baru ganti niche. Stayed to watch 43,6% jauh di atas video Inggris format lama (21,8%), masuk kisaran "lumayan". Kelemahan: durasi 38 detik terlalu panjang untuk rata-rata tonton ±11 detik.
- Diterapkan: rekomendasi Short maks ±28 detik.
