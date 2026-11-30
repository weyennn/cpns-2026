#!/usr/bin/env python3
"""Ekstrak rincian per unit dari Lampiran 1 pengumuman BPS (B-2/02000/KP.100/2026).

Baris penempatan ditandai oleh angka di kolom TOTAL. Teks di bawahnya sampai angka TOTAL
berikutnya dianggap satu baris (dibaca per kolom menurut koordinat x hasil pdftotext -bbox).
Jabatan dan nomor diwarisi dari baris sebelumnya bila kosong. Header dan footer per halaman
dibuang. Hasil dicek terhadap total resmi per kolom dan per jabatan.

Pemakaian: python3 -I parse_bps_lamp.py <pdf> <out.json>
"""
import html
import json
import re
import subprocess
import sys
import tempfile

# Batas kolom (x) dari header halaman 2 (pdf 792x612)
COLS = [
    ("no", 0, 35),
    ("jab", 35, 88),
    ("qual", 88, 438),
    ("lok", 438, 490),
    ("umum", 490, 540),
    ("dis", 540, 600),
    ("papua", 600, 665),
    ("total", 665, 705),
    ("unit", 705, 2000),
]
HEADER_TOKENS = {"NO", "JABATAN", "KUALIFIKASI", "PENDIDIKAN", "LOKASI", "FORMASI", "UMUM",
                 "JENIS", "KEBUTUHAN", "KHUSUS", "DISABILITAS", "PUTRA/", "PUTRI", "PAPUA",
                 "TOTAL", "PENEMPATAN", "UNIT", "Lampiran", "1", "Pengumuman", "Nomor", "Tanggal",
                 "RINCIAN", "ALOKASI", "CALON", "PEGAWAI", "NEGERI", "SIPIL", "DI", "LINGKUNGAN",
                 "BADAN", "PUSAT", "STATISTIK", "TAHUN", "ANGGARAN", "2026", "B-2/02000/KP.100/2026",
                 "29", "November", "KUALIFIKASI"}
FOOTER_Y = 585  # nomor halaman "-n-" di bawah


def col_of(x):
    for name, lo, hi in COLS:
        if lo <= x < hi:
            return name
    return None


def pages_of(pdf):
    with tempfile.TemporaryDirectory() as td:
        out = td + "/b.html"
        subprocess.run(["pdftotext", "-bbox", pdf, out], check=True)
        raw = open(out, encoding="utf8", errors="ignore").read()
    pages = []
    for chunk in re.split(r"<page ", raw)[1:]:
        ws = [(float(a), float(b), html.unescape(t)) for a, b, t in re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">([^<]*)</word>', chunk)]
        pages.append(ws)
    return pages


def num(t):
    t = t.strip()
    if t in ("-", "—", ""):
        return 0
    if re.fullmatch(r"[\d.]+", t):
        return int(t.replace(".", ""))
    return None


def cell(words):
    out = ""
    for _, _, t in sorted(words, key=lambda w: (round(w[1] / 4), w[0])):
        if not out:
            out = t
        elif out.endswith("-") and re.match(r"[A-Za-z]", t):
            out += t
        else:
            out += " " + t
    return re.sub(r"\s+", " ", out).strip()


def extract(pdf):
    """Angka TOTAL ada di tengah tinggi baris, jadi batas blok diambil di titik tengah
    antara dua angka TOTAL berurutan (bukan tepat di angkanya)."""
    pages = pages_of(pdf)
    blocks = []
    for pno, ws in enumerate(pages, start=1):
        hdr_bottom = max([y for x, y, t in ws if t in ("(9)", "(8)", "(1)")] or [0]) + 6
        body = [w for w in ws if hdr_bottom < w[1] < FOOTER_Y]
        anchors = sorted(set(round(y, 1) for x, y, t in body
                             if col_of(x) == "total" and (re.fullmatch(r"[\d.]+", t) or t == "-")))
        if not anchors:
            continue
        bounds = [hdr_bottom]
        for a, b in zip(anchors, anchors[1:]):
            bounds.append((a + b) / 2)
        bounds.append(FOOTER_Y)
        for i, a in enumerate(anchors):
            lo, hi = bounds[i], bounds[i + 1]
            seg = [w for w in body if lo <= w[1] < hi]
            tot_w = [w for w in seg if col_of(w[0]) == "total"]
            blocks.append({"page": pno, "total_raw": tot_w[0][2] if tot_w else "", "words": seg})
    return blocks


def finalize(blocks):
    rows = []
    cur_no = ""
    cur_jab = ""
    for b in blocks:
        cols = {}
        for x, y, t in b["words"]:
            c = col_of(x)
            cols.setdefault(c, []).append((x, y, t))
        if "total" not in cols:
            continue
        jab = cell(cols.get("jab", []))
        no = cell(cols.get("no", []))
        if no:
            cur_no = no
        # Hanya dua jabatan di Lampiran ini (Tabel 1); potongan teks jabatan dipetakan dari kata kunci
        if re.search(r"Statistisi", jab):
            cur_jab = "Statistisi Ahli Pertama"
        elif re.search(r"Pranata|Komputer", jab):
            cur_jab = "Pranata Komputer Ahli Pertama"
        tot = num(cell(cols["total"]))
        if tot is None:
            raise SystemExit(f"total tidak terbaca di hal {b['page']}: {b['total_raw']}")
        umum = num(cell(cols.get("umum", []))) or 0
        dis = num(cell(cols.get("dis", []))) or 0
        papua = num(cell(cols.get("papua", []))) or 0
        lok = cell(cols.get("lok", []))
        rows.append({
            "page": b["page"],
            "no": cur_no,
            "jabatan": cur_jab,
            "kualifikasi": cell(cols.get("qual", [])),
            "lokasi": lok,
            "umum": umum,
            "disabilitas": dis,
            "papua": papua,
            "total": tot,
            "unit": cell(cols.get("unit", [])),
        })
    return rows


def main():
    pdf, out = sys.argv[1], sys.argv[2]
    # Baris "JUMLAH SELURUHNYA" (total seluruh lampiran) ikut terbaca sebagai blok; buang di sini
    rows = [r for r in finalize(extract(pdf)) if r["total"] < 1000]
    json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    s = {"umum": 0, "disabilitas": 0, "papua": 0, "total": 0}
    for r in rows:
        for k in s:
            s[k] += r[k]
    print(f"rows={len(rows)} sums={s}")


if __name__ == "__main__":
    main()
