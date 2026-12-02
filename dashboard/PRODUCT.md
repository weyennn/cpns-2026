# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primary**: Calon pelamar CPNS 2026 di Indonesia lintas semua jenjang pendidikan (SLTA/SMK, D-III, D-IV/S-1, Profesi, S-2, S-3), semua program studi, dan seluruh jalur kebutuhan (Umum, Cum Laude, Penyandang Disabilitas, Putra/i Papua) yang perlu menyaring dan membandingkan formasi pada 24 instansi pusat sebelum menentukan satu pilihan pendaftaran di portal SSCASN.
- **Focused workflow**: Pelamar dengan kriteria spesifik (contoh profil bawaan: S-1 Statistika, Penyandang Disabilitas, Pusat Jakarta) yang menyimpan daftar pendek kandidat di browser dan menggunakan ulang profil filter antar kunjungan.

## Product Purpose

Menghimpun, menormalkan, dan menyajikan rincian formasi dari pengumuman resmi PDF tiap instansi pusat CPNS 2026 dalam satu ruang kerja agar pelamar dapat:
- Mencari kecocokan program studi, jabatan, instansi, wilayah/provinsi, batas IPK, dan skema SKB dengan cepat.
- Membandingkan syarat seleksi antar instansi secara berdampingan sebelum mengunci satu pilihan di SSCASN.
- Memantau progres rilis 24 instansi pusat, tenggat penting, jadwal nasional, dan nilai ambang batas SKD.

Sukses berarti pelamar langsung menemukan kandidat formasi yang memenuhi syarat mereka, memahami batas keakuratan data yang masih bertanda draft/SK sementara/perlu dicek, dan memverifikasi rinciannya ke dokumen PDF resmi maupun SSCASN.

## Positioning

Pencari formasi CPNS 2026 lintas instansi yang dibangun langsung dari ekstraksi pengumuman resmi PDF dan regulasi BKN/KemenPANRB dengan rekonsiliasi angka total per instansi, perbandingan syarat seleksi berdampingan, penanda kehati-hatian baris ("Perlu dicek"), serta tautan langsung ke salinan PDF sumber resmi.

## Operating Context

- **Regulasi acuan**: Surat Kepala BKN No. `7758/B-KS.04.01/SD/K/2026` (24 instansi pusat, tanpa formasi daerah, target nasional 154.052 formasi, rilis pengumuman bertahap 25 November - 9 Desember 2026, pendaftaran 27 November - 21 Desember 2026 di `https://sscasn.bkn.go.id`) dan KepmenPANRB No. `674 Tahun 2026` (nilai ambang batas SKD, bobot SKD 40% + SKB 60%, pemakaian ulang nilai SKD TA 2024).
- **Ritual pengguna**: Pelamar hanya boleh memilih satu instansi di SSCASN, sehingga alur kerja nyatanya adalah menyaring ribuan rincian formasi, menandai kandidat dengan bintang favorit, membandingkan bobot SKB/IPK/ikatan dinas antar instansi, lalu membuka PDF resmi untuk memastikan syarat dokumen sebelum tenggat 21 Desember 2026.

## Capabilities and Constraints

- **Arsitektur & hosting**: Aplikasi web statis HTML, CSS, dan vanilla JavaScript tanpa build step, ditayangkan lewat Cloudflare Worker dari repositori GitHub `weyennn/cpns-2026` branch `main`.
- **Fitur wajib dipertahankan**:
  - Ringkasan cakupan nasional, sebaran status 24 instansi, rincian kuota per jalur, dan hitung mundur tenggat penting (`meta.deadlines`).
  - Pencarian instan, pintasan prodi populer, 8 filter kombinasi (kata kunci, instansi, jenjang, jalur kebutuhan, wilayah, provinsi, skema SKB, batas IPK), pengurutan, jumlah baris per halaman, ekspor CSV, serta Favorit dan Profil tersimpan di `localStorage`.
  - Penanda "Perlu dicek" untuk baris hasil inferensi lokasi/kualifikasi/sertifikat (`f`: `lokasi`, `kualifikasi`, `sertifikat`) dan jendela rincian prodi lengkap beserta daftar PDF sumber resmi.
  - Analitik sebaran formasi dengan tombol sertakan/keluarkan Kemenhut (70.000 kursi), dimensi Jenjang/Jalur/Wilayah, dan 12 prodi teratas yang bisa diklik untuk menyaring tabel.
  - Perbandingan syarat seleksi antar instansi (dengan filter skema SKB), pantauan status rilis 24 instansi pusat, jadwal nasional, nilai ambang batas SKD, ketentuan pakai ulang nilai SKD 2024, serta tombol mode terang dan mode gelap.
- **Batasan konten & data**:
  - Alat bantu independen, bukan situs resmi pemerintah; semua angka harus bersumber dari `dashboard/data/cpns2026.json` tanpa angka rekaan.
  - Perlu memperbarui teks statis yang tertinggal dari rilis sebelumnya (referensi Netlify yang sudah tidak dipakai dan angka jumlah instansi hardcoded yang masih tertulis 12/13 pada beberapa kontrol HTML).
  - Sebagian instansi belum lengkap: Kemenkeu masih SK sementara (1.915 formasi belum dipecah), Kemenkes baru Info STR, 7 instansi masih menunggu pengumuman, dan sekitar 70% baris berlokasi provinsi "Tidak dirinci" (didominasi Kemenhut).

## Brand Commitments

- **Nama produk**: Peta Formasi CPNS 2026.
- **Batasan aset & gaya tulisan**: Tanpa logo, lambang, atau ilustrasi instansi pemerintah; tanpa emoji di seluruh UI dan kode; tanpa karakter em dash.

## Evidence on Hand

- `dashboard/data/cpns2026.json`: dataset terverifikasi per 2 Desember 2026 berisi 8.234 rincian penempatan, 100.468 formasi, 16 instansi dengan rincian angka (15 lengkap, 1 SK sementara, 1 Info STR, 7 menunggu), dan 1.546 `qualSets`.
- `dashboard/dokumen/`: 30 berkas PDF sumber resmi pengumuman instansi dan surat BKN/KemenPANRB yang ditautkan di rincian dan kartu instansi.
- `dashboard/scripts/build_data.py`: skrip pembangun dataset dari folder `../parsed/` dengan assertion rekonsiliasi angka total tiap instansi.

## Product Principles

- **Kejelasan keputusan di atas hiasan**: Setiap kontrol, angka, dan tabel membantu pelamar mengerucutkan satu pilihan instansi secara cepat dan akurat.
- **Transparansi batasan data**: Status SK sementara, info parsial, draft, dan penanda "Perlu dicek" selalu tampak jelas dan tertaut ke PDF sumber.
- **Perbandingan yang adil di tengah ketimpangan skala**: Sediakan sudut pandang dengan dan tanpa Kemenhut (70.000 formasi) agar instansi lain tetap terbaca.
- **Ketahanan di semua perangkat dan kondisi**: Berjalan cepat di desktop, tablet, dan ponsel, lengkap dengan state muat, kosong, galat, serta dukungan keyboard penuh.

## Accessibility & Inclusion

- Mode terang dan mode gelap sama-sama memenuhi kontras minimum WCAG AA (4,5:1 teks normal, 3:1 teks besar dan elemen antarmuka).
- Navigasi keyboard penuh (`Tab`, `Enter`, `Space`, dan `Escape` untuk menutup dialog/laci), indikator fokus jelas, dan target sentuh mobile minimal 44px.
- Perhatian khusus pada kemudahan menyaring formasi jalur Penyandang Disabilitas dan keterbacaan tabel/kartu syarat seleksi.
