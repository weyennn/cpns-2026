# Peta Formasi CPNS 2026

Dashboard statis (HTML, CSS, JavaScript murni tanpa build step) untuk mencari, menyaring, dan membandingkan formasi CPNS 2026 di instansi pusat.

## Fitur

- Cari dan saring formasi per kata kunci, instansi, jenjang, jalur kebutuhan, wilayah, **provinsi**, IPK, dan skema SKB; ekspor CSV.
- **Favorit**: tombol bintang di tiap baris, lalu tombol "Favorit (n)" untuk melihat daftarnya. Disimpan di browser (`localStorage`), tanpa akun, dan tidak dikirim ke mana pun.
- **Filter tersimpan**: "Simpan Filter" lalu "Terapkan Tersimpan" untuk memakai ulang kombinasi filter milik pengguna di browser (`localStorage`).
- **Perlu dicek**: penanda pada baris yang lokasinya diperkirakan dari nama unit atau kualifikasinya diambil dari baris lain (saat ini KKP dan BPS); alasannya tampil di rincian.
- **Tenggat penting**: hitung mundur dari jadwal BKN (`meta.deadlines` di dataset).
- Rincian per baris menautkan PDF sumber resmi dari folder `dokumen/`.

## Struktur Berkas

- `index.html` - halaman utama dashboard
- `styles.css` - tata letak responsif, mode terang dan mode gelap
- `app.js` - logika pencarian, filter, favorit dan profil, grafik interaktif, rincian prodi, dan ekspor CSV
- `data/cpns2026.json` - dataset terverifikasi hasil ekstraksi pengumuman resmi (8.256 rincian, 100.753 formasi dari 17 instansi yang sudah terbit angka per 3 Des 2026 + pantauan 24 instansi pusat)
- `netlify.toml` - konfigurasi publish statis dan header keamanan/cache untuk Netlify
- `scripts/build_data.py` - skrip Python untuk membangun ulang `data/cpns2026.json` saat dokumen pengumuman instansi baru ditambahkan ke `../parsed/`
- `DESIGN.md` - arah desain, palet terverifikasi WCAG AA, dan alasan keputusan antarmuka

## Cara Deploy ke Netlify

### Opsi 1: Netlify Drop (paling cepat, tanpa Git)
1. Buka `https://app.netlify.com/drop`.
2. Seret langsung folder `dashboard/` ke area unggah.
3. Situs langsung aktif dan dapat diberi subdomain kustom di Netlify.

### Opsi 2: Hubungkan Repositori Git
1. Push isi folder `dashboard/` ke repositori GitHub/GitLab.
2. Di Netlify pilih **Add new site -> Import an existing project**.
3. Biarkan **Build command** kosong dan atur **Publish directory** ke `.` (atau `dashboard` jika satu repositori dengan folder proyek).

## Cara Memperbarui Data Saat Instansi Baru Rilis

Setelah dokumen PDF baru diunduh dan diparsing ke `/Users/wayeien/Documents/CPNS2026/parsed/`, perbarui parser instansi terkait di `scripts/build_data.py`, lalu jalankan:

```bash
python3 scripts/build_data.py --out data/cpns2026.json
```

Unggah ulang folder `dashboard/` (atau push ke Git) agar Netlify menayangkan data terbaru.
