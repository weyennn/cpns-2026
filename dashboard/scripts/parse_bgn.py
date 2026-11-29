"""Ekstrak lampiran Pengumuman BGN (PDF, KepmenPANRB 651/2026) ke JSON.

Pakai: python3 -I parse_bgn.py <BGN PENGUMUMAN.pdf> <keluaran.json>
Butuh `pdftotext` (poppler). Kolom lampiran: NO | JABATAN | KUALIFIKASI | UNIT | ALOKASI,
dipisah berdasarkan posisi x kata (pdftotext -bbox) agar tahan terhadap spasi yang rapat.
"""
import html
import json
import re
import subprocess
import sys

# batas kolom relatif terhadap x kolom NO (nomor baris berada di x ~ 69 pada halaman normal)
B_JAB, B_KUAL, B_UNIT, B_ALO = 85, 200, 480, 715
NO_X = 69

WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">([^<]*)</word>')


def pages(pdf):
    out = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True, check=True).stdout
    for chunk in out.split("<page ")[1:]:
        yield [(float(x), float(y), html.unescape(t)) for x, y, t in WORD.findall(chunk)]


def parse(pdf):
    rows, cur = [], None
    for words in pages(pdf):
        hdr = [w for w in words if w[2] == "ALOKASI"]
        if not hdr or not any(w[2] == "UNIT" for w in words):
            continue
        hy = hdr[0][1]
        foot = [w[1] for w in words if w[2] == "Dokumen"]
        cut = (min(foot) - 8) if foot else 10 ** 6
        body = [w for w in words if hy + 6 < w[1] < cut]
        nums = [w for w in body if re.fullmatch(r"\d{1,3}", w[2]) and w[0] < 140]
        if not nums:
            # halaman tanpa nomor baru: lanjutan baris sebelumnya
            off = 0
        else:
            off = min(w[0] for w in nums) - NO_X
        lines = {}
        for x, y, t in body:
            lines.setdefault(round(y / 3), []).append((x - off, t))
        for key in sorted(lines):
            ws = sorted(lines[key])
            cells = {"no": [], "jab": [], "kual": [], "unit": [], "alo": []}
            for x, t in ws:
                col = "no" if x < B_JAB else "jab" if x < B_KUAL else "kual" if x < B_UNIT else "unit" if x < B_ALO else "alo"
                cells[col].append(t)
            if cells["jab"] and cells["jab"][0] == "JUMLAH" or (not cells["no"] and cells["jab"] == [] and cells["alo"] and not cur):
                cur = None
                continue
            if cells["no"] and re.fullmatch(r"\d{1,3}", cells["no"][0]):
                cur = {"no": int(cells["no"][0]), "jabatan": [], "kual": [], "unit": [], "alokasi": None}
                rows.append(cur)
            if cur is None:
                continue
            cur["jabatan"] += cells["jab"]
            cur["kual"] += cells["kual"]
            cur["unit"] += cells["unit"]
            if cells["alo"] and cur["alokasi"] is None and re.fullmatch(r"\d{1,3}(?:\.\d{3})*", cells["alo"][0]):
                cur["alokasi"] = int(cells["alo"][0].replace(".", ""))
    for r in rows:
        r["jabatan"] = re.sub(r"\s+", " ", " ".join(r["jabatan"])).strip()
        r["unit"] = re.sub(r"\s+", " ", " ".join(r["unit"])).strip()
        r["kual"] = re.sub(r"\s*\|\s*", " | ", re.sub(r"\s+", " ", " ".join(r["kual"])).strip())
    return rows


if __name__ == "__main__":
    rows = parse(sys.argv[1])
    total = sum(r["alokasi"] or 0 for r in rows)
    print("baris", len(rows), "total", total, "tanpa alokasi", [r["no"] for r in rows if r["alokasi"] is None][:10])
    print("urut 1..N:", [r["no"] for r in rows] == list(range(1, len(rows) + 1)))
    json.dump({"rows": rows}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ---- tabel kebutuhan khusus di badan pengumuman (cum laude dan disabilitas) ----

def parse_special(pdf, first_page=7, last_page=10):
    out = subprocess.run(["pdftotext", "-bbox", "-f", str(first_page), "-l", str(last_page), pdf, "-"],
                         capture_output=True, text=True, check=True).stdout
    tables, cur = [], []
    for chunk in out.split("<page ")[1:]:
        words = sorted([(float(y), float(x), html.unescape(t)) for x, y, t in WORD.findall(chunk)])
        hdrs = [w for w in words if w[2] == "ALOKASI"]
        juml = [w for w in words if w[2] == "JUMLAH"]
        foot = [w[0] for w in words if w[2] == "Dokumen"]
        end_page = (min(foot) - 8) if foot else 10 ** 6
        segs = []
        # segmen: dari header ke JUMLAH (atau akhir halaman)
        starts = [h[0] for h in hdrs]
        for s in starts:
            ends = [j[0] for j in juml if j[0] > s]
            segs.append((s, min(ends) if ends else end_page, bool(ends)))
        for s, e, closed in segs:
            seg = [w for w in words if s + 6 < w[0] < e + (3 if closed else 0)]
            anchors = [(w[0], int(w[2])) for w in seg if w[1] >= 495 and re.fullmatch(r"\d{1,3}", w[2])]
            rows = [{"y": y, "alokasi": a, "jabatan": [], "unit": []} for y, a in anchors]
            if rows and not closed and not cur:
                pass
            for y, x, t in seg:
                if x >= 495 or x < 170 and re.fullmatch(r"\d{1,3}", t):
                    continue
                if t == "JUMLAH":
                    continue
                if not rows:
                    continue
                near = min(rows, key=lambda r: abs(r["y"] - y))
                (near["jabatan"] if x < 310 else near["unit"]).append((y, x, t))
            for r in rows:
                for k in ("jabatan", "unit"):
                    r[k] = re.sub(r"\s+", " ", " ".join(t for _, _, t in sorted(r[k]))).strip()
            cur.extend(rows)
            if closed:
                total = next((int(w[2]) for w in words if w[0] > e - 1 and w[0] < e + 4 and w[1] >= 495 and re.fullmatch(r"\d+", w[2])), None)
                tables.append({"jumlah": total, "rows": cur})
                cur = []
    return tables


if __name__ == "__main__" and len(sys.argv) > 3:
    tabs = parse_special(sys.argv[1])
    print("tabel khusus:", [(t["jumlah"], len(t["rows"]), sum(r["alokasi"] for r in t["rows"])) for t in tabs])
    json.dump(tabs, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
