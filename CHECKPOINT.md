# CHECKPOINT CPNS 2026

### SNAPSHOT 2026-11-29 (23:09 WIB) - BGN rilis dan masuk dashboard (12 instansi, 86.815 formasi) (baca ini dulu)

- **Rilis baru**: Badan Gizi Nasional (BGN), Pengumuman 001/PANSELNAS.BGN/XI/2026 (KepmenPANRB 651/2026), terbit 28 Nov 2026 di `bgn.go.id`; PDF 167 halaman disimpan di `Informasi/BGN PENGUMUMAN.pdf` (+ salinan `dashboard/dokumen/bgn-pengumuman.pdf`). 1.618 formasi = 1.563 Umum, 33 Disabilitas, 6 Papua, 16 Cum Laude; 15 jabatan, 509 unit; IPK 3,00 (disabilitas/Papua 2,75); SKB CAT BKN saja.
- **Pengecekan portal resmi (29 Nov malam)**: BPS (`casn.bps.go.id`) baru memuat surat jadwal BKN 7758/2026, belum ada pengumuman formasi; Kemenag situs dalam perbaikan; Kemendikdasmen "Segera dibuka"; Kementan "Segera hadir"; tidak terjangkau dari sini: portal Kemenkeu, Kemenpora, KKP, BIN, Kemendiktisaintek. Dokumen baru lain di Downloads: `buku_panduan_pendaftaran_sscasn_v1_1.pdf` (panduan, belum dipakai).
- **Perubahan dashboard** (`dashboard/`): `scripts/parse_bgn.py` (lampiran per posisi kata + tabel kebutuhan khusus), `parse_bgn()` di `scripts/build_data.py` dengan assert 509 baris / 1.618 / 16 Cum Laude / 30 Disabilitas; `parsed/BGN/lampiran.json` dan `khusus.json`. Dataset kini 12 instansi, 5.667 rincian, 86.815 formasi (56,4% target nasional; Umum 83.531, Disabilitas 330, Cum Laude 157, Papua 882, Belum Dipecah 1.915). Teks angka manual di `index.html`, `app.js`, `README.md` disesuaikan.
- **Batasan data BGN**: 6 kuota Papua dan 3 kuota Disabilitas Biro Umum dan Keuangan tidak dirinci per unit, tercatat di kolom Umum (BGN: Umum 1.572, Disabilitas 30).
- **Hasil pencarian S-1 Statistik + Disabilitas + Jakarta**: BGN Penelaah Teknis Kebijakan, 19 unit pusat Jakarta, 21 kursi Disabilitas (IPK min 2,75; SKB CAT saja); Kemenhut Perencana Ahli Pertama (S-1 Statistika) 3 kursi Disabilitas Jakarta; Kemenkum Analis KI 4 Disabilitas (penempatan "Pusat dan Kantor Wilayah", belum pasti Jakarta). BPS dan Kemenkeu (164 Statistika, belum dipecah) belum final.
- **Titik simpan**: GitHub `weyennn/cpns-2026` branch `main`; commit sebelumnya `b88b34e`, commit BGN menyusul pada snapshot ini. Tidak ada arsip zip.
- **Sisa pekerjaan**: pantau BPS dan 10 instansi lain sampai 9 Des 2026; deploy dashboard ke Netlify (publish dir `dashboard`); verifikasi ejaan prodi ijazah (Statistik vs Statistika) dan unit pilihan di SSCASN sebelum 21 Des 2026.

### SNAPSHOT 2026-11-29 (22:53 WIB, lama, digantikan snapshot 2026-11-29 23:09 WIB) - dashboard bergaya sidebar multi-halaman, PDF sumber per instansi, dan push ke GitHub (baca ini dulu)

- **Titik simpan**: repo `https://github.com/weyennn/cpns-2026.git` (private), branch `main`, commit `ff638a3` (awal) dan `9f75480` (dashboard baru + PDF). Tidak ada arsip zip baru (sesuai aturan).
- **Perubahan sejak snapshot sebelumnya** (`/Users/wayeien/Documents/CPNS2026/dashboard/`):
  - Gaya diganti dua kali: pertama mengikuti `Downloads/DESIGN (5).md` (Brex: putih + oranye), lalu diganti gambar acuan pengguna (sidebar navy, kartu putih, aksen biru). Elemen UGM pada gambar acuan sengaja tidak dipakai (web biasa, merek teks "Peta Formasi CPNS 2026").
  - Layout: sidebar + topbar, lima halaman lewat hash URL (Ringkasan, Cari Formasi, Analitik, Instansi & Jadwal, Pengaturan), drawer menu di bawah 900px, pencarian topbar menuju Cari Formasi. Font Inter. Mode gelap tetap ada.
  - Kurangi "AI slop" dan kapsul: tag, chip, filter aktif jadi teks biasa; status pakai titik warna; tab bergaris bawah; angka ringkasan satu baris polos; donat diganti batang status; footer satu paragraf; nomor section dibuang.
  - PDF sumber: 18 berkas (59 MB) di `dashboard/dokumen/`, peta instansi ke dokumen di `app.js` (`DOCS`), tampil di jendela Rincian, kartu instansi, dan kotak SKD (dokumen acuan MenPANRB). Duplikat dibuang; untuk pasangan hampir sama dipilih berkas berawalan "Formasi" (BSSN, Kemenkes, Kemenkeu), BPK.pdf, dan subfolder BPKP; belum dibuktikan versi mana yang terbaru.
  - `DESIGN.md` dashboard ditulis ulang; `.gitignore` mengecualikan `.impeccable/` (screenshot), kartu akun pribadi, `dashboard.zip`, `.DS_Store`.
- **Keputusan pengguna**: pakai gaya gambar acuan, tanpa unsur UGM; sedikit kapsul; sertakan PDF di setiap rincian; commit dan push semua.
- **Catatan teknis**: skill `antislop` tidak ada di mesin ini (dipakai daftar pola impeccable + detektor). Uji tampilan lewat `impeccable shot` ke server lokal `python3 -m http.server 8765` di folder dashboard. Tampilan HP dan drawer menu belum dilihat penuh; jendela Rincian dengan daftar PDF belum diklik langsung.
- **Sisa pekerjaan**: deploy ke Netlify (publish dir `dashboard`); pantau 12 instansi yang belum rilis; kembali ke pencarian pribadi S-1 Statistik (+ Disabilitas + Jakarta) memakai dashboard; verifikasi unit Kemenkum Analis KI di SSCASN sebelum 21 Des 2026.

### SNAPSHOT 2026-11-29 (01:27 WIB, lama, digantikan snapshot 2026-11-29 22:53 WIB) - Kemenhut terparsing penuh (70.000 formasi) dan dashboard publik CPNS 2026 siap deploy Netlify (baca ini dulu)

- **Tambahan data instansi yang sudah diparsing (`/Users/wayeien/Documents/CPNS2026/parsed`)**:
  - **Kementerian Kehutanan (Kemenhut)** (rilis 28 Nov 2026): Pengumuman 19 halaman diparsing via Doclingo (`parsed/Kemenhut/Pengumuman CPNS Kemenhut 2026/document.md`), dan Lampiran 630 halaman diekstrak presisi via `pypdfium2` (`parsed/Kemenhut/Lampiran Pengumuman CPNS Kemenhut 2026/Lampiran Pengumuman CPNS Kemenhut 2026.json` & `.md`), terverifikasi tepat **3.281 baris = 70.000 formasi** (69.274 Umum, 26 Disabilitas, 700 Putra/i Papua).
  - **Formasi KEJAGUNG** (10 halaman pindaian cuplikan KepmenPANRB 638/2026) diparsing ke `parsed/Formasi KEJAGUNG/`; angka resmi tetap merujuk `KEJAKSAAN PENGUMUMAN` (1.660 formasi).
  - **Peta kelengkapan 24 instansi pusat per 29 Nov 2026**: **12/24 ada di lokal** (10 pengumuman lengkap: Kemenhut 70.000, Mahkamah Agung 4.430, BPKP 2.007, Kejagung 1.660, Kemenkum 1.297, Kemenham 1.000, Kemenkop 986, BPK 952, POLRI 750, BSSN 200; 1 SK sementara: Kemenkeu 1.915 formasi; 1 Info STR: Kemenkes); **12/24 masih menunggu rilis** (BPS, BGN, Kemenag, Kemendukbangga, Kemendiktisaintek, Kemendikdasmen, KKP, Kementan, Kemenimipas, Kemenlu, Kemenpora, BIN).
- **Dashboard publik CPNS 2026 siap deploy Netlify (`/Users/wayeien/Documents/CPNS2026/dashboard/`)**:
  - Dibuat general untuk pencari informasi CPNS 2026 lintas semua jurusan, jenjang (SLTA/SMK sampai S-3), jalur (Umum, Cum Laude, Disabilitas, Putra/i Papua), dan instansi.
  - Berkas siap publish: `index.html`, `styles.css`, `app.js`, `data/cpns2026.json` (1,84 MB mentah / 72,8 KB gzip; 5.158 rincian, **85.197 formasi** terrekonsiliasi 100% dari 11 instansi bernilai angka: Umum 81.959, Papua 882, Disabilitas 300, Cum Laude 141, Belum Dipecah SK Kemenkeu 1.915), `netlify.toml`, `scripts/build_data.py`, `DESIGN.md`, `README.md`.
  - Fitur utama: pencarian instan & 7 filter kombinasi, ekspor CSV hasil filter, modal rincian daftar prodi penuh, grafik interaktif dengan tombol sertakan/keluarkan Kemenhut (70.000), tabel perbandingan syarat IPK/usia/SKB/gaji/ikatan dinas, tracker status 24 instansi pusat, jadwal nasional & passing grade KepmenPANRB 674/2026, serta mode terang + mode gelap.
  - Verifikasi teknis selesai di Chrome headless: 0 console error, 0 exception, 0 request gagal, 22 pasangan warna lulus WCAG AA, bebas overflow di 1440px / 820px / 375px, target sentuh mobile >= 44px, 0 em dash, 0 emoji.
- **Langkah berikutnya**:
  1. Deploy folder `/Users/wayeien/Documents/CPNS2026/dashboard/` ke Netlify (seret ke Netlify Drop atau hubungkan repo Git dengan publish dir `.` / `dashboard`).
  2. Pantau rilis PDF 12 instansi tersisa plus pengumuman penuh Kemenkeu/Kemenkes selama 29 Nov - 9 Des 2026; saat dokumen baru masuk ke `Informasi/` dan selesai diparsing ke `parsed/`, tambah parsernya di `dashboard/scripts/build_data.py` lalu bangun ulang `dashboard/data/cpns2026.json`.
  3. Untuk pencarian pribadi (S-1 Statistika + Disabilitas + Jakarta), pantau BPS dan Pengumuman Seleksi Kemenkeu serta verifikasi unit penempatan Kemenkum Analis KI di SSCASN sebelum batas pendaftaran **21 Desember 2026**.

### SNAPSHOT 2026-11-28 (01:07 WIB, lama, digantikan snapshot 2026-11-29 01:27 WIB) - daftar resmi 24 instansi pusat CPNS 2026 & hasil cek live portal pengumuman

- **Kebijakan & daftar resmi nasional (Surat Kepala BKN No. `7758/B-KS.04.01/SD/K/2026`, 24 Nov 2026)**:
  - CPNS 2026 hanya membuka **24 instansi pusat** (tidak ada Pemda; **Bappenas, BRIN, Komdigi, Kemensos tidak membuka**) dengan total **154.052 formasi** (sektor statistik & data pembangunan: **7.285 formasi**).
  - Pengumuman tiap instansi rilis bertahap **25 November - 9 Desember 2026**; pendaftaran **27 November - 21 Desember 2026** di `https://sscasn.bkn.go.id`.
- **Peta 24 instansi vs folder lokal (`/Users/wayeien/Documents/CPNS2026/parsed`)**:
  - **11 instansi sudah ada di lokal**: 9 pengumuman lengkap (BPKP, Kemenkum, Kemenkop, POLRI, BPK, BSSN, Kejaksaan Agung, Kemenham, Mahkamah Agung) + 2 baru sebagian (**Kemenkeu** baru KepmenPANRB No. 675/2026 total 1.915 formasi / 164 untuk S-1 Statistika pusat; **Kemenkes** baru Info STR).
  - **13 instansi belum ada di lokal**: **BPS** (prioritas utama untuk S-1 Statistik), **BGN**, **Kemenag**, **Kemendukbangga**, **Kemendiktisaintek**, **Kemendikdasmen**, **KKP**, **Kementan**, **Kemenhut** (70.000 formasi), **Kemenimipas**, **Kemenlu**, **Kemenpora**, **BIN**.
- **Hasil cek live portal resmi (28 Nov 2026, 01:03 WIB)**:
  - `sscasn.bkn.go.id`: **aktif (HTTP 200, CASN 2026)**.
  - Belum menayangkan PDF pengumuman 2026: `casn.kemkes.go.id` ("Segera Dibuka!"), `casn.kehutanan.go.id` ("Segera Hadir"), `casn.pertanian.go.id` ("Segera hadir", `waktuBuka: null`), `casn.bps.go.id` ("Website Sudah Dimigrasi"), `casn.kemenag.go.id` & `casn.kemendikdasmen.go.id` (belum 2026), `bgn.go.id` (belum ada CPNS 2026 di beranda).
  - Tidak merespons / diblokir saat cek: `rekrutmen.kemenkeu.go.id`, `kemenkeu.go.id`, `bin.go.id`, dan beberapa subdomain `casn.*` (timeout); `kemenpora.go.id` (HTTP 403).
- **Langkah berikutnya**:
  1. Pantau berkala fitur Cari Formasi di `https://sscasn.bkn.go.id` serta portal **BPS**, **Kemenkeu**, **Kemenag**, **BGN**, dan **Kemendukbangga** selama jendela rilis 28 Nov - 9 Des 2026.
  2. Setelah PDF pengumuman baru diunduh ke `/Users/wayeien/Documents/CPNS2026/Informasi`, jalankan parsing batch Doclingo (`md,json`) ke `parsed/`, ekstrak, dan saring untuk **S-1 Statistika (`S.Stat.`) + Khusus Disabilitas + Jakarta**.
  3. Verifikasi dropdown unit penempatan **Kemenkum Analis KI (4 Disabilitas)** dan ejaan prodi ijazah di SSCASN sebelum batas pendaftaran **21 Desember 2026**.

### SNAPSHOT 2026-11-28 (lama, digantikan snapshot 2026-11-28 01:07 WIB) - batch parsing 23 dokumen selesai, 11 instansi tersaring untuk S-1 Statistik + Disabilitas + Jakarta

- **Lokasi proyek**: `/Users/wayeien/Documents/CPNS2026`
  - Dokumen sumber: `/Users/wayeien/Documents/CPNS2026/Informasi` (23 dokumen didukung: 20 PDF, 3 DOCX; folder `BSSN/` kosong).
  - Hasil parsing Doclingo (`md,json` + gambar): `/Users/wayeien/Documents/CPNS2026/parsed` berisi **25 arsip `.zip` valid** (2 lama + 23 baru, total 18,93 MB) dan **24 folder ekstrak** (369 berkas, 50,09 MB). Arsip `.zip` asli tetap dipertahankan.
  - Catatan duplikat: `Informasi/BPK.pdf` dan `Informasi/BPK/BPK.pdf` memiliki SHA-256 identik; diparsing sekali lalu disalin ke `parsed/BPK/BPK.zip` dan diekstrak di `parsed/BPK/BPK/`.
  - Akses API parsing: `https://dts-lab.web.id/doclingo/` (Doclingo v0.4.0) terverifikasi aktif (HTTP 200) memakai variabel `DOCLINGO_AGENT_KEY` dari `/Users/wayeien/apikeybaru.md` lewat `curl` (catatan: `Python-urllib` diblokir Cloudflare Error 1010; nilai kunci tidak disimpan di log/catatan).

- **Profil & kriteria pencarian pengguna**:
  - Kualifikasi: **Sarjana Statistik (`S.Stat.`)** (perhatikan kesesuaian ejaan prodi di ijazah: `S-1 Statistika` vs `S-1 Statistik`).
  - Prioritas: **Formasi Khusus Penyandang Disabilitas** dan penempatan **Jakarta**.
  - Batas waktu pendaftaran mayoritas instansi: **27 November s.d. 21 Desember 2026** di `https://sscasn.bkn.go.id`.

- **Hasil saringan 11 instansi yang sudah tersedia di `parsed/`**:
  - **5 instansi membuka formasi S-1 Statistik/Statistika**:
    1. **Kemenkum** (`parsed/Kemenkum/Kemenkum.md`) - `Analis Kekayaan Intelektual Ahli Pertama`: total 134 (Umum 123, Cum Laude 3, **Disabilitas 4**, OAP 4), prodi `S-1 Statistika`, penempatan `"Unit Pusat dan Kantor Wilayah"`, IPK >= 2,75, SKB murni CAT (60%). **Peringatan**: formasi khusus dibatasi pada **disabilitas fisik mandiri** (tanpa bantuan orang lain/alat bantu khusus), suket wajib dari RS Pemerintah atau RS TNI/Polri (tidak menyebut Puskesmas), dan video YouTube memperlihatkan kondisi fisik.
    2. **Kemenkeu** (`parsed/CPNS Kemenkeu/CPNS Kemenkeu.md`) - `Penelaah Teknis Kebijakan`: **164 formasi** di 19 unit pusat Jakarta (DJP 80, DJBC 53, DJPb 6, Ditjen SPSK 6, Setjen/Itjen/DJPK/DJA/BPPK 19) untuk `S-1 Statistika`/`S-1 Statistik`. Berkas ini baru KepmenPANRB No. 675/2026 (penetapan total), belum Pengumuman Seleksi Kemenkeu yang merinci porsi Disabilitas dan syarat seleksi.
    3. **Kemenkop** (`parsed/Kemenkop/document.md`) - 100% unit pusat Jakarta, IPK >= 2,75, SKB CAT (60%), 0 Disabilitas untuk Statistik: `Statistisi Ahli Pertama` 15 (Umum 14, Cum Laude 1; `S-1 Statistika`), `Perencana Ahli Pertama` 8 (Umum 7, Cum Laude 1; `S-1 Statistik`), `Pranata Humas Ahli Pertama` 2 (Umum 2; `S-1 Statistika`).
    4. **POLRI** (`parsed/POLRI CPNS/document.md`) - IPK >= 2,75, ada SKB Tambahan (Rikkes, PMK, Tes Psikologi Polri), 0 Disabilitas untuk Statistik: `Statistisi Ahli Pertama` 3 (Umum 2, Cum Laude 1; Mabes Polri Jakarta; `S-1 Statistik`/`S-1 Statistika`), `Analis Keuangan Pusat & Daerah` 44 Umum di 41 unit Polda (termasuk 3 di Polda Metro Jaya Jakarta; `S-1 Statistika`). (Juga 2 formasi dosen S-2/S-3 Statistika di STIK.)
    5. **BPKP** (`parsed/BPKP/BPKP ALOKASI/BPKP ALOKASI.md` & `BPKP RINCIAN.md`) - `Statistisi Ahli Pertama`: **8 Umum** (0 Disabilitas), 100% unit pusat Jakarta, 8 varian S-1 Statistik/Statistika, IPK >= 3,00, penghasilan Rp9,6-11,5 jt, ikatan wajib kerja 5 tahun (ganti rugi Rp50 jt), SKB CAT (30%) + Psikotes (24%, ambang batas 61) + Wawancara (6%).
  - **6 instansi tanpa formasi S-1 Statistik**: BPK, BSSN, Kemenkes (berkas hanya Info STR), Kejaksaan, Kemenham, Mahkamah Agung.
  - **Aturan nasional (KepmenPANRB No. 674/2026 di `parsed/Mekanisme CPNS dan Passing Grade/`)**: pelamar disabilitas tetap diperbolehkan melamar Formasi Umum (wajib deklarasi disabilitas + suket dokter RS Pemerintah/Puskesmas + video singkat) dengan mengikuti ambang batas SKD Umum (TWK >= 65, TIU >= 80, TKP >= 166). Formasi Khusus Disabilitas memakai ambang batas kumulatif >= 286, TIU >= 60. Nilai SKD TA 2024 dapat dipakai ulang.

- **Kesimpulan sementara**: belum ada formasi di berkas saat ini yang 100% pasti menggabungkan **Khusus Disabilitas + Jakarta saja + S-1 Statistik**. Dua kandidat terkuat untuk dipantau adalah **Pengumuman Seleksi Kemenkeu** dan pengecekan unit penempatan **Kemenkum Analis KI** di SSCASN, sambil menunggu pengumuman instansi lain.

- **Langkah berikutnya**:
  1. Saat dokumen formasi baru ditambahkan ke `Informasi/`, jalankan ulang parsing batch Doclingo (`md,json`) ke `parsed/` dan ekstrak, lalu saring ulang untuk `S-1 Statistik`/`S-1 Statistika` + Disabilitas + Jakarta.
  2. Cek Pengumuman Seleksi resmi **Kemenkeu** (porsi Disabilitas dari 164 kursi pusat) dan dropdown penempatan **Kemenkum Analis KI** di portal SSCASN.
  3. Pantau tenggat pendaftaran 21 Desember 2026.
