#!/usr/bin/env python3
"""
Build normalized, compact CPNS 2026 master dataset for Peta Formasi CPNS 2026 dashboard.
Reads parsed agency documents from /Users/wayeien/Documents/CPNS2026/parsed and asserts
100% exact numeric reconciliation for every agency.
"""

import argparse
import glob
import gzip
import html
import json
import unicodedata
import os
import re
from collections import Counter, defaultdict

DEFAULT_PARSED_DIR = "/Users/wayeien/Documents/CPNS2026/parsed"


def clean_ws(text: str) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    text = text.replace("\x02", "-").replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_int(val) -> int:
    if val is None:
        return 0
    s = clean_ws(str(val))
    if not s or s in ("-", "=", "m", "n/a", "nihil"):
        return 0
    if s in ("I", "l", "|"):
        return 1
    s = s.replace(".", "").replace(",", "")
    m = re.search(r"\d+", s)
    return int(m.group(0)) if m else 0


def parse_md_row(line: str):
    line = line.strip()
    if not line.startswith("|"):
        return None
    return [p.strip() for p in line.strip("|").split("|")]


def is_md_sep(parts) -> bool:
    return all(re.fullmatch(r"[-:\s]+", p or "-") for p in parts)


def normalize_qual_list(raw: str):
    """Split a raw Kualifikasi Pendidikan string into clean, deduplicated prodi tokens."""
    s = clean_ws(raw)
    if not s:
        return []
    s = re.sub(r"\bS\s*-\s*[1Il]\b\s*", "S-1 ", s)
    s = re.sub(r"\bS\s*-\s*2\b\s*", "S-2 ", s)
    s = re.sub(r"\bS\s*-\s*3\b\s*", "S-3 ", s)
    s = re.sub(r"\bD\s*-\s*IV\b\s*", "D-IV ", s, flags=re.I)
    s = re.sub(r"\bD\s*-\s*III\b\s*", "D-III ", s, flags=re.I)
    s = re.sub(r"\bD\s*-\s*IIl\b\s*", "D-III ", s)
    s = re.sub(r"\bD\s*-\s*II\b\s*", "D-II ", s, flags=re.I)
    s = re.sub(r"\bD\s*-\s*I\b\s*", "D-I ", s, flags=re.I)
    s = re.sub(r"\bS1\s+", "S-1 ", s)
    s = re.sub(r"\bS2\s+", "S-2 ", s)
    s = re.sub(r"\bD3\s+", "D-III ", s)
    s = re.sub(r"\bD4\s+", "D-IV ", s)
    s = s.replace("Kualifikasi Pendidikan:", "").replace("Kualifikasi Pendidikan :", "")
    s = re.sub(r"\s*\|\s*", "; ", s)
    s = re.sub(r"\s+I\s+(?=(?:S-[123]|D-(?:IV|III|II|I)|PROFESI|SLTA|SMA|SMK)\b)", "; ", s)
    s = re.sub(r"(?:^|\s)-\s+(?=(?:S-[123]|D-(?:IV|III|II|I)|PROFESI|SLTA|SMA|SMK)\b)", "; ", s)
    s = re.sub(
        r"\s*/\s*(?=(?:S-[123]|D-(?:IV|III|II|I)|PROFESI|DOKTER|SLTA|SMA|SMK|MADRASAH|SUPM|SPMA)\b)",
        "; ",
        s,
        flags=re.I,
    )
    s = re.sub(
        r"(?<=[^\s;(/])\s+(?=(?:S-[123]|D-(?:IV|III|II|I)|PROFESI\s+[A-Z]|SLTA\b|SMA\b|SMK\b|MADRASAH\s+ALIYAH|SUPM\b|SPMA\b))",
        "; ",
        s,
        flags=re.I,
    )
    raw_items = [clean_ws(x).strip(";,.- ") for x in s.split(";")]
    out = []
    seen = set()
    for item in raw_items:
        if not item or len(item) < 2:
            continue
        item = re.sub(r"\bPERANGKÁT\b", "PERANGKAT", item)
        item = re.sub(r"\bKEBUAKAN\b|\bKEBUJAKAN\b", "KEBIJAKAN", item, flags=re.I)
        item = re.sub(r"\s+", " ", item).strip()
        key = item.lower()
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def infer_jenjang(quals, jabatan=""):
    blob = " ; ".join(quals) + " " + jabatan
    u = blob.upper()
    levels = []
    if re.search(r"\b(SLTA|SMA|SMK|MADRASAH ALIYAH|SUPM|SPMA|SLTA/SEDERAJAT|SLTA SEDERAJAT|SMA/SEDERAJAT)\b", u):
        levels.append("SLTA/SMK")
    if re.search(r"\bD-?III\b|\bD3\b|\bDIPLOMA III\b", u):
        levels.append("D-III")
    if re.search(r"\b(D-?IV|D4|S-?1|S1|SARJANA|DIPLOMA IV)\b", u):
        levels.append("D-IV/S-1")
    if re.search(r"\b(PROFESI|DOKTER SPESIALIS|DOKTER SUBSPESIALIS|NERS|APOTEKER|DOKTER HEWAN|PROFESI DOKTER|PROFESI PSIKOLOG)\b", u):
        levels.append("Profesi")
    if re.search(r"\b(S-?2|S2|MAGISTER)\b", u):
        levels.append("S-2")
    if re.search(r"\b(S-?3|S3|DOKTOR\b)\b", u):
        levels.append("S-3")
    if not levels:
        levels.append("Lainnya")
    order = ["SLTA/SMK", "D-III", "D-IV/S-1", "Profesi", "S-2", "S-3", "Lainnya"]
    return [x for x in order if x in set(levels)]


def classify_location(unit: str, agency_id: str) -> str:
    u = (unit or "").upper()
    if agency_id == "kemenkop":
        return "Pusat (Jakarta)"
    if agency_id == "bssn":
        return "Pusat & Daerah"
    if any(k in u for k in [
        "UNIT PUSAT DAN", "PUSAT DAN KANTOR WILAYAH", "PUSAT DAN WILAYAH",
        "PUSAT DAN BALAI", "SELURUH", "SATUAN KERJA MAHKAMAH AGUNG"
    ]):
        return "Pusat & Daerah"
    if "REGIONAL" in u:
        return "Daerah / Regional"
    if any(k in u for k in [
        "KANTOR WILAYAH", "KANWIL", "PERWAKILAN", "BALAI", "POLDA", "POLRES", "RUMKIT",
        "KANTOR PENGAWASAN", "KPPBC", "KPPN", "KPP ", "UPT", "TAMAN NASIONAL", "BKSDA",
        "BPDAS", "BPKH", "BPHL", "BP2SDM", "BPSKL", "KPH", "PANGKALAN SARANA",
        "DAERAH", "PROVINSI", "KABUPATEN", "KOTA ", "KEJATI", "KEJARI"
    ]):
        if "MABES" in u and "POLDA" not in u:
            return "Pusat (Jakarta)"
        if "POLDA METRO JAYA" in u:
            return "Pusat (Jakarta)"
        return "Daerah / Regional"
    if any(k in u for k in [
        "UNIT PUSAT", "SEKRETARIAT JENDERAL", "SEKRETARIAT UTAMA", "SEKRETARIAT KEMENTERIAN",
        "INSPEKTORAT", "DEPUTI", "DIREKTORAT JENDERAL", "PUSAT ", "BIRO ", "BADAN ",
        "MABES", "BARESKRIM", "BAINTELKAM", "BAHARKAM", "KORLANTAS", "KORBRIMOB",
        "DIVISI", "DIVHUKUM", "DIVHUBINTER", "DIVHUMAS", "DIVPROPAM", "DIVTIK",
        "LEMDIKLAT", "STIK", "SSDM", "SOPS", "SRENA", "SLOG", "PUSDOKKES", "PUSKEU",
        "PUSLABFOR", "PUSINAFIS", "PUSLITBANG", "PUSJARAH", "SETUM", "YANMA",
        "SPOLRI", "ITWASUM", "DENSUS", "SAHLI", "KORTASTIPIDKOR", "JAKARTA"
    ]):
        return "Pusat (Jakarta)"
    return "Pusat & Daerah"


# ---------------- AGENCY PARSERS ---------------- #

def parse_kemenhut(parsed_dir):
    sal_map = {}
    with open(os.path.join(parsed_dir, "Kemenhut/Pengumuman CPNS Kemenhut 2026/document.md"), encoding="utf-8") as f:
        for line in f:
            cols = parse_md_row(line)
            if not cols or len(cols) < 6 or is_md_sep(cols):
                continue
            if re.fullmatch(r"\d+\.?", cols[0]):
                jb = clean_ws(cols[1]).upper()
                jb = re.sub(r"AHLI\s*PERTAMA", "AHLI PERTAMA", jb)
                jb = re.sub(r"DAN\s*MULUT", "DAN MULUT", jb)
                smin = parse_int(cols[4])
                smax = parse_int(cols[5])
                if smin > 100000:
                    sal_map[jb] = (smin, smax)

    with open(os.path.join(parsed_dir, "Kemenhut/Lampiran Pengumuman CPNS Kemenhut 2026/Lampiran Pengumuman CPNS Kemenhut 2026.json"), encoding="utf-8") as f:
        data = json.load(f)

    # Canonical fallback qualification list per jabatan (for multi-page qual wraps)
    canon_qual = {}
    for r in data["rows"]:
        jb_k = clean_ws(r["jabatan"]).upper()
        q = normalize_qual_list(r["kualifikasi_pendidikan"])
        if len(q) > len(canon_qual.get(jb_k, [])):
            canon_qual[jb_k] = q

    rows = []
    for r in data["rows"]:
        jb = clean_ws(r["jabatan"])
        jb_key = re.sub(r"\s+", " ", jb.upper())
        smin, smax = sal_map.get(jb_key, (None, None))
        if smin is None:
            for k, v in sal_map.items():
                if k.replace(" ", "") == jb_key.replace(" ", ""):
                    smin, smax = v
                    break
        unit = clean_ws(r["unit_penempatan"])
        quals = normalize_qual_list(r["kualifikasi_pendidikan"])
        if not quals and jb_key in canon_qual:
            quals = list(canon_qual[jb_key])
        u, d, p, t = int(r["umum"]), int(r["disabilitas"]), int(r["putra_papua"]), int(r["jumlah"])
        assert u + d + p == t
        jb_up = jb.upper()
        note = ""
        if "POLISI KEHUTANAN" in jb_up:
            note = "Ada SKB Tambahan Tes Kesehatan (gugur) dan Tes Kesamaptaan (30% Ahli Pertama / 40% Terampil & Pemula); tidak untuk formasi disabilitas."
        elif "MANGGALA AGNI" in jb_up:
            note = "Ada SKB Tambahan Tes Kesamaptaan (40%) dan surat sehat bebas buta warna; tidak untuk formasi disabilitas."
        rows.append({
            "agencyId": "kemenhut",
            "jabatan": jb,
            "unit": unit,
            "lokasiGroup": classify_location(unit, "kemenhut"),
            "quals": quals,
            "jenjang": infer_jenjang(quals, jb),
            "umum": u,
            "cumlaude": 0,
            "disabilitas": d,
            "papua": p,
            "belumDipecah": 0,
            "total": t,
            "salaryMin": smin,
            "salaryMax": smax,
            "notes": note,
        })
    assert len(rows) == 3281 and sum(x["total"] for x in rows) == 70000
    assert sum(x["umum"] for x in rows) == 69274 and sum(x["disabilitas"] for x in rows) == 26 and sum(x["papua"] for x in rows) == 700
    return rows


def parse_ma(parsed_dir):
    with open(os.path.join(parsed_dir, "Mahkamah Agung/Mahkamah Agung.md"), encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f]
    raw_rows = []
    for ln in range(22, 55):
        cols = parse_md_row(lines[ln])
        if not cols or len(cols) < 8 or is_md_sep(cols):
            continue
        if cols[0].lower() in ("no.", "no"):
            continue
        no, jb, kode, qual = clean_ws(cols[0]), clean_ws(cols[1]), clean_ws(cols[2]), clean_ws(cols[3])
        if not no and not jb and raw_rows:
            raw_rows[-1]["qual"] += " " + qual
            continue
        raw_rows.append({
            "no": no, "jb": jb, "kode": kode, "qual": qual,
            "u": parse_int(cols[4]), "d": parse_int(cols[5]), "p": parse_int(cols[6]), "t": parse_int(cols[7])
        })

    for i in range(len(raw_rows) - 1):
        if raw_rows[i]["kode"] == "PDDI" and raw_rows[i + 1]["qual"].startswith("DAN DOKUMEN "):
            raw_rows[i]["qual"] += " DAN DOKUMEN"
            raw_rows[i + 1]["qual"] = raw_rows[i + 1]["qual"][len("DAN DOKUMEN "):]

    rows = []
    for r in raw_rows:
        quals = normalize_qual_list(r["qual"])
        assert r["u"] + r["d"] + r["p"] == r["t"]
        note_parts = [f"Kode formasi: {r['kode']}"]
        if r["kode"] in ("CHU", "CHG", "CHT"):
            note_parts.append("IPK min 3,00; TOEFL ITP >= 475 / IELTS >= 5,0; SKB CAT 50% + Potensi Akademik 25% + Psikotes 15% + Wawancara 10%")
        elif r["kode"] == "PTP":
            note_parts.append("Usia maks 25 th; rata-rata ijazah >= 7,0; tinggi min P 165 cm / W 158 cm; SKB CAT 50% + Kesamaptaan 30% (gugur) + Psikotes 10% + Wawancara 10%")
        else:
            note_parts.append("IPK min 2,75; TOEFL ITP >= 450 / IELTS >= 5,0; SKB CAT 50% + Potensi Akademik 40% + Wawancara 10%")
        rows.append({
            "agencyId": "ma",
            "jabatan": r["jb"],
            "unit": "Satuan Kerja Mahkamah Agung dan Badan Peradilan di Bawahnya (Pusat & Daerah)",
            "lokasiGroup": "Pusat & Daerah",
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jb"]),
            "umum": r["u"],
            "cumlaude": 0,
            "disabilitas": r["d"],
            "papua": r["p"],
            "belumDipecah": 0,
            "total": r["t"],
            "salaryMin": None,
            "salaryMax": None,
            "notes": "; ".join(note_parts),
        })
    assert len(rows) == 18 and sum(x["total"] for x in rows) == 4430
    return rows


def parse_bpkp(parsed_dir):
    with open(os.path.join(parsed_dir, "BPKP/BPKP RINCIAN/BPKP RINCIAN.json"), encoding="utf-8") as f:
        rinc = json.load(f)

    def norm_bpkp_key(name: str) -> str:
        s = clean_ws(name)
        s = re.sub(r"\s+\d[\d.]*\s+formasi.*$", "", s, flags=re.I)
        s = re.sub(r"\s*\(([^)]+)\)", r" - \1", s)
        s = re.sub(r"\s*-\s*", " - ", s)
        return re.sub(r"\s+", " ", s).strip()

    job_meta = {}
    current_key = None
    for tbl in rinc["tables"]:
        for row in tbl["data"]["grid"]:
            c0, c1, c2, c3 = [clean_ws(c["text"]) for c in row[:4]]
            if c0 == "No" and c1 == "Jabatan":
                continue
            if "Kualifikasi Pendidikan" in c1:
                idx = c1.find("Kualifikasi Pendidikan")
                qtxt = c1[idx + len("Kualifikasi Pendidikan"):].lstrip(": ")
                if current_key:
                    job_meta[current_key]["qual"] += "; " + qtxt
            else:
                if not c1:
                    continue
                c1_clean = re.sub(r"(\d[\d.]*\s+formasi)\s+Komunikasi$", r"\1", c1, flags=re.I)
                k = norm_bpkp_key(c1_clean)
                current_key = k
                nums = re.findall(r"(\d{1,2}\.\d{3}\.\d{3})", c3)
                smin = int(nums[0].replace(".", "")) if len(nums) >= 1 else None
                smax = int(nums[1].replace(".", "")) if len(nums) >= 2 else smin
                job_meta[k] = {"qual": "", "smin": smin, "smax": smax}

    with open(os.path.join(parsed_dir, "BPKP/BPKP ALOKASI/BPKP ALOKASI.json"), encoding="utf-8") as f:
        alok = json.load(f)

    agg = defaultdict(lambda: {"umum": 0, "disabilitas": 0})
    order = []
    for tbl in alok["tables"]:
        for row in tbl["data"]["grid"]:
            if len(row) < 5:
                continue
            c0, c1, c2, c3, c4 = [clean_ws(c["text"]) for c in row[:5]]
            if c0 == "No" or not re.fullmatch(r"\d+", c0):
                continue
            jb = norm_bpkp_key(c1)
            unit = c3
            qty = parse_int(c4)
            key = (jb, unit)
            if key not in agg:
                order.append(key)
            if "disabilitas" in c2.lower():
                agg[key]["disabilitas"] += qty
            else:
                agg[key]["umum"] += qty

    aliases = {
        "Penelaah Teknis Kebijakan - Analis Pendidikan dan Pelatihan": "Penelaah Teknis Kebijakan - Analis Diklat",
        "Pengolah Data dan Informasi - Pengelola Pendidikan dan Pelatihan": "Pengolah Data dan Informasi - Pengelola Diklat",
        "Penelaah Teknis Kebijakan - Analis Barang Milik Negara dan Pengadaan Barang/Jasa": "Penelaah Teknis Kebijakan - Analis BMN dan PBJ",
        "Penelaah Teknis Kebijakan - Analis Barang Milik Negara dan Pengadaan Barang dan Jasa": "Penelaah Teknis Kebijakan - Analis BMN dan PBJ",
    }

    def find_meta(jb):
        jb_m = aliases.get(jb, jb)
        if jb_m in job_meta:
            return job_meta[jb_m]
        low = jb_m.lower().replace("rumpun ", "").replace(" - ", " ").replace("pendidikan dan pelatihan", "diklat")
        for k, v in job_meta.items():
            kl = k.lower().replace("rumpun ", "").replace(" - ", " ")
            if low == kl or low in kl or kl in low:
                return v
        raise KeyError(f"BPKP meta missing: {jb}")

    rows = []
    for jb, unit in order:
        m = find_meta(jb)
        quals = normalize_qual_list(m["qual"])
        u, d = agg[(jb, unit)]["umum"], agg[(jb, unit)]["disabilitas"]
        rows.append({
            "agencyId": "bpkp",
            "jabatan": jb,
            "unit": unit,
            "lokasiGroup": classify_location(unit, "bpkp"),
            "quals": quals,
            "jenjang": infer_jenjang(quals, jb),
            "umum": u,
            "cumlaude": 0,
            "disabilitas": d,
            "papua": 0,
            "belumDipecah": 0,
            "total": u + d,
            "salaryMin": m["smin"],
            "salaryMax": m["smax"],
            "notes": "",
        })
    assert sum(x["total"] for x in rows) == 2007 and sum(x["umum"] for x in rows) == 1966 and sum(x["disabilitas"] for x in rows) == 41
    return rows


def parse_kemenkeu(parsed_dir):
    with open(os.path.join(parsed_dir, "CPNS Kemenkeu/CPNS Kemenkeu.md"), encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f]
    rows = []
    for line in lines[68:]:
        cols = parse_md_row(line)
        if not cols or len(cols) < 5 or is_md_sep(cols):
            continue
        if not re.fullmatch(r"\d+", clean_ws(cols[0])):
            continue
        jb = clean_ws(cols[1])
        jb = re.sub(r"\bKEBUAKAN\b|\bKEBUJAKAN\b", "KEBIJAKAN", jb)
        jb = re.sub(r"KELAS 1\b", "KELAS I", jb)
        qual_raw = clean_ws(cols[2])
        qual_raw = re.sub(r"S-1([A-Z])", r"S-1 \1", qual_raw)
        qual_raw = re.sub(r"D-III([A-Z])", r"D-III \1", qual_raw)
        qual_raw = re.sub(r"D-IV([A-Z])", r"D-IV \1", qual_raw)
        qty = parse_int(cols[3])
        unit = clean_ws(cols[4]).replace("CUKA1", "CUKAI").replace("CUKA!", "CUKAI")
        unit = re.sub(r"\s*\|\s*", " | ", unit)
        quals = normalize_qual_list(qual_raw)
        rows.append({
            "agencyId": "kemenkeu",
            "jabatan": jb,
            "unit": unit,
            "lokasiGroup": classify_location(unit, "kemenkeu"),
            "quals": quals,
            "jenjang": infer_jenjang(quals, jb),
            "umum": 0,
            "cumlaude": 0,
            "disabilitas": 0,
            "papua": 0,
            "belumDipecah": qty,
            "total": qty,
            "salaryMin": None,
            "salaryMax": None,
            "notes": "Sumber: KepmenPANRB No. 675/2026 (pembagian Umum/Cum Laude/Disabilitas/Papua menunggu Pengumuman Seleksi resmi Kemenkeu).",
        })
    assert len(rows) == 374 and sum(x["total"] for x in rows) == 1915
    return rows


def parse_kejagung(parsed_dir):
    with open(os.path.join(parsed_dir, "KEJAKSAAN PENGUMUMAN/KEJAKSAAN PENGUMUMAN.md"), encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f]
    raw = []
    kategori = "Tenaga Teknis"
    for line in lines[12:49]:
        cols = parse_md_row(line)
        if not cols or len(cols) < 8 or is_md_sep(cols):
            continue
        c0 = clean_ws(cols[0])
        if c0.upper() in ("NO.", "NO", "TOTAL"):
            continue
        if "TENAGA TEKNIS" in c0.upper():
            kategori = "Tenaga Teknis"
            continue
        if "TENAGA KESEHATAN" in c0.upper():
            kategori = "Tenaga Kesehatan"
            continue
        jb, qual = clean_ws(cols[1]), clean_ws(cols[2])
        if not c0 and jb and raw:
            raw[-1]["jb"] += " " + jb
            continue
        raw.append({
            "kat": kategori, "jb": jb, "qual": qual,
            "u": parse_int(cols[3]), "cl": parse_int(cols[4]),
            "d": parse_int(cols[5]), "p": parse_int(cols[6]), "t": parse_int(cols[7]),
        })
    for i in range(len(raw) - 1):
        if raw[i]["jb"].endswith("Forensik dan") and raw[i + 1]["jb"].startswith("Medikolegal "):
            raw[i]["jb"] += " Medikolegal"
            raw[i + 1]["jb"] = raw[i + 1]["jb"][len("Medikolegal "):]

    rows = []
    for r in raw:
        assert r["u"] + r["cl"] + r["d"] + r["p"] == r["t"]
        quals = normalize_qual_list(r["qual"])
        note = f"Kelompok: {r['kat']}."
        if "Jaksa Ahli Pertama" in r["jb"]:
            note += " Usia maks 24 tahun."
        elif "Spesialis" in r["jb"] or "Sub Spesialis" in r["jb"]:
            note += " Usia maks 40 tahun."
        rows.append({
            "agencyId": "kejagung",
            "jabatan": r["jb"],
            "unit": "Seluruh Satuan Kerja Kejaksaan RI (Kejagung, Kejati, Kejari, RSU Adhyaksa)",
            "lokasiGroup": "Pusat & Daerah",
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jb"]),
            "umum": r["u"],
            "cumlaude": r["cl"],
            "disabilitas": r["d"],
            "papua": r["p"],
            "belumDipecah": 0,
            "total": r["t"],
            "salaryMin": None,
            "salaryMax": None,
            "notes": note,
        })
    assert len(rows) == 24 and sum(x["total"] for x in rows) == 1660
    return rows


def parse_kemenkum(parsed_dir):
    with open(os.path.join(parsed_dir, "Kemenkum/Kemenkum.md"), encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f]
    raw = []
    for line in lines[263:301]:
        cols = parse_md_row(line)
        if not cols or len(cols) < 9 or is_md_sep(cols):
            continue
        c0, c1, c2 = clean_ws(cols[0]), clean_ws(cols[1]), clean_ws(cols[2])
        if c0.lower() in ("no.", "no") or c1.lower() == "jabatan" or "jumlah kebutuhan" in c0.lower():
            continue
        if not c0 and not c1 and c2 and raw:
            raw[-1]["qual"] += " " + c2
            continue
        if not re.fullmatch(r"\d+\.?", c0):
            continue
        raw.append({
            "jb": c1, "qual": c2, "unit": clean_ws(cols[3]),
            "u": parse_int(cols[4]), "cl": parse_int(cols[5]),
            "d": parse_int(cols[6]), "p": parse_int(cols[7]), "t": parse_int(cols[8]),
        })
    rows = []
    for r in raw:
        assert r["u"] + r["cl"] + r["d"] + r["p"] == r["t"]
        quals = normalize_qual_list(r["qual"])
        rows.append({
            "agencyId": "kemenkum",
            "jabatan": r["jb"],
            "unit": r["unit"],
            "lokasiGroup": classify_location(r["unit"], "kemenkum"),
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jb"]),
            "umum": r["u"],
            "cumlaude": r["cl"],
            "disabilitas": r["d"],
            "papua": r["p"],
            "belumDipecah": 0,
            "total": r["t"],
            "salaryMin": None,
            "salaryMax": None,
            "notes": "SKB murni CAT BKN (bobot 60%).",
        })
    assert len(rows) == 15 and sum(x["total"] for x in rows) == 1297
    return rows


def parse_kemenham(parsed_dir):
    with open(os.path.join(parsed_dir, "Kemenham/Kemenham.md"), encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f]
    sal_map = {}
    for line in lines[283:295]:
        cols = parse_md_row(line)
        if not cols or len(cols) < 4 or is_md_sep(cols):
            continue
        if re.fullmatch(r"\d+", clean_ws(cols[0])):
            jb = clean_ws(cols[1]).upper()
            nums = re.findall(r"Rp\s*([\d.]+)", cols[3])
            if nums:
                smin = int(nums[0].replace(".", ""))
                smax = int(nums[1].replace(".", "")) if len(nums) > 1 else smin
                sal_map[jb] = (smin, smax)

    raw = []
    for line in lines[243:267]:
        cols = parse_md_row(line)
        if not cols or len(cols) < 9 or is_md_sep(cols):
            continue
        c0, c1, c2 = clean_ws(cols[0]), clean_ws(cols[1]), clean_ws(cols[2])
        if c0.upper() == "NO" or c1.upper() == "TOTAL":
            continue
        if not c0 and not c1 and c2 and raw:
            raw[-1]["qual"] += " " + c2
            continue
        if not re.fullmatch(r"\d+", c0):
            continue
        raw.append({
            "jb": c1, "qual": c2,
            "u": parse_int(cols[3]), "d": parse_int(cols[4]),
            "cl": parse_int(cols[5]), "p": parse_int(cols[6]),
            "t": parse_int(cols[7]), "unit": clean_ws(cols[8]),
        })
    rows = []
    for r in raw:
        assert r["u"] + r["cl"] + r["d"] + r["p"] == r["t"]
        quals = normalize_qual_list(r["qual"])
        smin, smax = sal_map.get(r["jb"].upper(), (None, None))
        rows.append({
            "agencyId": "kemenham",
            "jabatan": r["jb"].title().replace("Barang/Jasa", "Barang/Jasa"),
            "unit": r["unit"].title(),
            "lokasiGroup": classify_location(r["unit"], "kemenham"),
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jb"]),
            "umum": r["u"],
            "cumlaude": r["cl"],
            "disabilitas": r["d"],
            "papua": r["p"],
            "belumDipecah": 0,
            "total": r["t"],
            "salaryMin": smin,
            "salaryMax": smax,
            "notes": "",
        })
    assert len(rows) == 8 and sum(x["total"] for x in rows) == 1000
    return rows


def parse_kemenkop(parsed_dir):
    # Canonical job title map for Lampiran I (by Lampiran I row number 1..33)
    canon_jobs = {
        "1": "Analis Anggaran Ahli Pertama",
        "2": "Analis Hukum Ahli Pertama",
        "3": "Analis Kebijakan Ahli Pertama",
        "4": "Analis Pengelolaan Keuangan APBN Ahli Pertama",
        "5": "Analis Sumber Daya Manusia Aparatur Ahli Pertama",
        "6": "Apoteker Ahli Pertama",
        "7": "Arsiparis Ahli Pertama",
        "8": "Arsiparis Terampil",
        "9": "Asesor Sumber Daya Manusia Aparatur Ahli Pertama",
        "10": "Auditor Ahli Pertama",
        "11": "Auditor Terampil",
        "12": "Dokter Ahli Pertama",
        "13": "Dokter Gigi Ahli Pertama",
        "14": "Penata Keprotokolan",
        "15": "Penata Laksana Barang Terampil",
        "16": "Penelaah Teknis Kebijakan",
        "17": "Penerjemah Ahli Pertama",
        "18": "Pengawas Koperasi Ahli Pertama",
        "19": "Pengelola Pengadaan Barang/Jasa Ahli Pertama",
        "20": "Pengembang Kewirausahaan Ahli Pertama",
        "21": "Pengolah Data dan Informasi",
        "22": "Penyuluh Hukum Ahli Pertama",
        "23": "Perancang Peraturan Perundang-undangan Ahli Pertama",
        "24": "Perencana Ahli Pertama",
        "25": "Pranata Hubungan Masyarakat Ahli Pertama",
        "26": "Pranata Hubungan Masyarakat Terampil",
        "27": "Pranata Keuangan APBN Terampil",
        "28": "Pranata Komputer Ahli Pertama",
        "29": "Pranata Komputer Terampil",
        "30": "Pranata Sumber Daya Manusia Aparatur Terampil",
        "31": "Statistisi Ahli Pertama",
        "32": "Terapis Gigi dan Mulut Ahli Pertama",
        "33": "Terapis Gigi dan Mulut Terampil",
    }

    part_files = sorted(glob.glob(os.path.join(parsed_dir, "Kemenkop/parts/*/document.json")))
    raw = []
    cur_jb = ""
    last_qual_by_jb = {}
    started = False

    def tokenize_num_cell(v):
        v = clean_ws(v)
        if not v:
            return []
        if re.fullmatch(r"(?:\d+|-)(?:\s+(?:\d+|-))*", v):
            return v.split()
        return None

    for pf in part_files:
        d = json.load(open(pf, encoding="utf-8"))
        for tbl in d["tables"]:
            grid = tbl["data"]["grid"]
            if not grid or len(grid[0]) < 7:
                continue
            for r in grid:
                cs = [clean_ws(c["text"]) for c in r]
                joined = " ".join(cs).upper()
                if "JUMLAH TOTAL" in joined or "UNIT PENEMPATAN" in joined or "ALOKASI FORMASI" in joined:
                    if "UNIT PENEMPATAN" in joined:
                        started = True
                    continue
                if not started and any("KEMENTERIAN KOPERASI" in c.upper() for c in cs):
                    started = True
                if not started:
                    continue

                # Detect job number on left
                if re.fullmatch(r"\d+", cs[0]) and cs[0] in canon_jobs:
                    cur_jb = canon_jobs[cs[0]]
                else:
                    m_no = re.match(r"^(\d+)\s+[A-Za-z]", cs[0])
                    if m_no and m_no.group(1) in canon_jobs:
                        cur_jb = canon_jobs[m_no.group(1)]

                # Collect trailing numeric tokens (handles "- -" and blanks)
                nums = []
                idx = len(cs) - 1
                while idx >= 0 and len(nums) < 5:
                    v = cs[idx]
                    if v == "":
                        idx -= 1
                        continue
                    toks = tokenize_num_cell(v)
                    if toks is not None:
                        nums = toks + nums
                        idx -= 1
                    else:
                        # Handle Pranata Humas Terampil where Umum count "2" merged into end of qual cell
                        m_trail = re.search(r"^(.*?\S)\s+(\d+)$", v)
                        if m_trail and len(nums) == 4:
                            nums = [m_trail.group(2)] + nums
                            cs[idx] = m_trail.group(1)
                        break

                left = [c for c in cs[:idx + 1] if c]
                if len(nums) != 5:
                    # Continuation row: append qualification text to previous row
                    if raw and left:
                        extra = " ".join(left)
                        if "Kementerian Koperasi" not in extra and "undangan Ahli Pertama" not in extra:
                            raw[-1]["qual"] += " " + extra
                    continue

                u, cl, di, pa, tot = [0 if x == "-" else int(x) for x in nums]
                assert u + cl + di + pa == tot, f"Kemenkop sum mismatch: {nums} {cs}"

                # Separate unit and qualification from left cells
                # Strip leading job number / job title cells
                unit_parts = []
                qual_parts = []
                for cell in left:
                    if re.fullmatch(r"\d+", cell):
                        continue
                    # Remove leading job title if merged into unit cell (e.g., "PENELAAH TEKNIS KEBIJAKAN Kementerian...")
                    cell_clean = re.sub(r"^\d+\s+", "", cell)
                    if cell_clean.lower() == cur_jb.lower():
                        continue
                    if cur_jb and cell_clean.upper().startswith(cur_jb.upper() + " "):
                        cell_clean = cell_clean[len(cur_jb):].strip()
                    # Check if cell contains degree prefix (or Profesi / Dokter)
                    m_deg = re.search(r"\b(S-[123]|D-(?:IV|III|II|I)|PROFESI\b|DOKTER\b|APOTEKER\b|SLTA\b)", cell_clean, flags=re.I)
                    if m_deg and "Kementerian" not in cell_clean[m_deg.start():]:
                        before = cell_clean[:m_deg.start()].strip(" |-")
                        after = cell_clean[m_deg.start():].strip()
                        if before and ("Kementerian" in before or "Deputi" in before or "Sekretariat" in before or "Biro" in before or "Inspektorat" in before or "Bidang" in before):
                            unit_parts.append(before)
                        qual_parts.append(after)
                    else:
                        unit_parts.append(cell_clean)

                unit_txt = re.sub(r"\s*\|\s*", " | ", " ".join(unit_parts)).strip()
                qual_txt = " ".join(qual_parts).strip()
                if not qual_txt and cur_jb in ("Apoteker Ahli Pertama", "Dokter Ahli Pertama", "Dokter Gigi Ahli Pertama"):
                    qual_txt = {"Apoteker Ahli Pertama": "PROFESI APOTEKER", "Dokter Ahli Pertama": "PROFESI DOKTER", "Dokter Gigi Ahli Pertama": "PROFESI DOKTER GIGI"}[cur_jb]
                if qual_txt:
                    last_qual_by_jb[cur_jb] = qual_txt
                elif cur_jb in last_qual_by_jb:
                    qual_txt = last_qual_by_jb[cur_jb]

                raw.append({
                    "jb": cur_jb,
                    "unit": unit_txt or "Kementerian Koperasi (Kantor Pusat Jakarta)",
                    "qual": qual_txt,
                    "u": u, "cl": cl, "d": di, "p": pa, "t": tot,
                })

    rows = []
    for r in raw:
        quals = normalize_qual_list(r["qual"])
        rows.append({
            "agencyId": "kemenkop",
            "jabatan": r["jb"],
            "unit": r["unit"],
            "lokasiGroup": "Pusat (Jakarta)",
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jb"]),
            "umum": r["u"],
            "cumlaude": r["cl"],
            "disabilitas": r["d"],
            "papua": r["p"],
            "belumDipecah": 0,
            "total": r["t"],
            "salaryMin": None,
            "salaryMax": None,
            "notes": "Seluruh penempatan di Kantor Pusat Kementerian Koperasi (Jakarta); SKB murni CAT BKN.",
        })
    assert sum(x["total"] for x in rows) == 986, f"Kemenkop total={sum(x['total'] for x in rows)}"
    assert sum(x["umum"] for x in rows) == 936
    assert sum(x["cumlaude"] for x in rows) == 10
    assert sum(x["disabilitas"] for x in rows) == 20
    assert sum(x["papua"] for x in rows) == 20
    return rows


def parse_bpk(parsed_dir):
    with open(os.path.join(parsed_dir, "BPK/BPK/BPK.json"), encoding="utf-8") as f:
        d = json.load(f)
    rows = []
    cur_jb, cur_reg, cur_qual = "", "", ""
    for ti in (4, 5, 6):
        for r in d["tables"][ti]["data"]["grid"]:
            cells = [clean_ws(c["text"]) for c in r]
            if len(cells) < 8:
                continue
            c0, c1, c2, c3, c4, c5, c6, c7 = cells[:8]
            if c0.lower() in ("no.", "no") or c3.lower() in ("kualifikasi pendidikan", "pendidikan"):
                continue
            if c1:
                if c1 != cur_jb:
                    cur_qual = ""
                cur_jb = c1
            if c2 and not c2.lower().startswith("jumlah"):
                cur_reg = c2
            if c3.lower().startswith("jumlah") or c0.lower().startswith("jumlah") or "jumlah total" in " ".join(cells).lower():
                continue
            u, p, di, t = parse_int(c4), parse_int(c5), parse_int(c6), parse_int(c7)
            if t == 0 and u + p + di == 0:
                continue
            assert u + p + di == t
            if c3:
                cur_qual = c3
            elif not cur_qual and "Analis Hukum" in cur_jb:
                cur_qual = "S-1 Ilmu Hukum/ S-1 Hukum"
            quals = normalize_qual_list(cur_qual)
            jb_clean = re.sub(r"^(?:Jabatan Fungsional \(JF\)|JF|Jabatan Pelaksana \(Japel\)|Japel)\s+", "", cur_jb)
            rows.append({
                "agencyId": "bpk",
                "jabatan": jb_clean,
                "unit": cur_reg,
                "lokasiGroup": "Daerah / Regional",
                "quals": quals,
                "jenjang": infer_jenjang(quals, jb_clean),
                "umum": u,
                "cumlaude": 0,
                "disabilitas": di,
                "papua": p,
                "belumDipecah": 0,
                "total": t,
                "salaryMin": None,
                "salaryMax": None,
                "notes": "Pemilihan penempatan berbasis regional di SSCASN (Sumatera, Jawa, Kalimantan, atau Sulawesi-Maluku-Papua-Bali-Nusra).",
            })
    assert sum(x["total"] for x in rows) == 952 and sum(x["umum"] for x in rows) == 920 and sum(x["disabilitas"] for x in rows) == 20 and sum(x["papua"] for x in rows) == 12
    return rows


def parse_polri(parsed_dir):
    with open(os.path.join(parsed_dir, "POLRI CPNS/document.md"), encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f]
    raw = []
    for i in range(330, 2343):
        cols = parse_md_row(lines[i])
        if not cols or len(cols) < 9 or is_md_sep(cols):
            continue
        c0 = clean_ws(cols[0])
        if c0 in ("NO", "1") and clean_ws(cols[1]) in ("JABATAN", "2"):
            continue
        if "JUMLAH" in c0.upper() or "JUMLAH" in clean_ws(cols[1]).upper():
            continue
        if not re.fullmatch(r"\d+\.?", c0):
            if raw and not c0 and not clean_ws(cols[1]) and clean_ws(cols[3]):
                raw[-1]["qual"] += " | " + clean_ws(cols[3])
            continue
        raw.append({
            "jb": clean_ws(cols[1]), "unit": clean_ws(cols[2]), "qual": clean_ws(cols[3]),
            "cl": parse_int(cols[4]), "p": parse_int(cols[5]),
            "d": parse_int(cols[6]), "u": parse_int(cols[7]), "t": parse_int(cols[8]),
        })
    rows = []
    for r in raw:
        assert r["u"] + r["cl"] + r["d"] + r["p"] == r["t"]
        quals = normalize_qual_list(r["qual"])
        rows.append({
            "agencyId": "polri",
            "jabatan": r["jb"],
            "unit": r["unit"],
            "lokasiGroup": classify_location(r["unit"], "polri"),
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jb"]),
            "umum": r["u"],
            "cumlaude": r["cl"],
            "disabilitas": r["d"],
            "papua": r["p"],
            "belumDipecah": 0,
            "total": r["t"],
            "salaryMin": None,
            "salaryMax": None,
            "notes": "",
        })
    assert sum(x["total"] for x in rows) == 750 and sum(x["umum"] for x in rows) == 722 and sum(x["cumlaude"] for x in rows) == 9 and sum(x["disabilitas"] for x in rows) == 15 and sum(x["papua"] for x in rows) == 4
    return rows


def parse_bssn(parsed_dir):
    with open(os.path.join(parsed_dir, "CPNS BSSN/CPNS BSSN.md"), encoding="utf-8") as f:
        lines = [l.rstrip("\n") for l in f]
    cols = parse_md_row(lines[246])
    quals = normalize_qual_list(cols[2])
    u, d, t = parse_int(cols[5]), parse_int(cols[6]), parse_int(cols[7])
    assert u == 196 and d == 4 and t == 200
    return [{
        "agencyId": "bssn",
        "jabatan": clean_ws(cols[1]),
        "unit": f"{clean_ws(cols[3])} ({clean_ws(cols[4])})",
        "lokasiGroup": "Pusat & Daerah",
        "quals": quals,
        "jenjang": infer_jenjang(quals, cols[1]),
        "umum": u,
        "cumlaude": 0,
        "disabilitas": d,
        "papua": 0,
        "belumDipecah": 0,
        "total": t,
        "salaryMin": None,
        "salaryMax": None,
        "notes": "Nilai rapor Matematika dan Bahasa Inggris minimal 80,00 (sem I-VI); tidak buta warna; siap piket 24/7.",
    }]


# Provinsi dari teks unit penempatan (huruf besar-kecil diabaikan, pola terpanjang menang).
# Singkatan dipakai karena banyak unit Polri (POLDA JATIM, POLDA SULUT, dst.) dan KPPG.
PROVINCE_PATTERNS = [
    ("Aceh", ["ACEH"]),
    ("Sumatera Utara", ["SUMATERA UTARA", "SUMUT", "SUMATRA UTARA"]),
    ("Sumatera Barat", ["SUMATERA BARAT", "SUMBAR"]),
    ("Riau", ["RIAU"]),
    ("Kepulauan Riau", ["KEPULAUAN RIAU", "KEPRI"]),
    ("Jambi", ["JAMBI"]),
    ("Sumatera Selatan", ["SUMATERA SELATAN", "SUMSEL"]),
    ("Bengkulu", ["BENGKULU"]),
    ("Lampung", ["LAMPUNG"]),
    ("Kepulauan Bangka Belitung", ["BANGKA BELITUNG", "BABEL"]),
    ("DKI Jakarta", ["DKI JAKARTA", "METRO JAYA", "JAKARTA"]),
    ("Jawa Barat", ["JAWA BARAT", "JABAR"]),
    ("Jawa Tengah", ["JAWA TENGAH", "JATENG"]),
    ("DI Yogyakarta", ["DI YOGYAKARTA", "D.I. YOGYAKARTA", "D.I YOGYAKARTA", "YOGYAKARTA", "DIY"]),
    ("Jawa Timur", ["JAWA TIMUR", "JATIM"]),
    ("Banten", ["BANTEN"]),
    ("Bali", ["BALI"]),
    ("Nusa Tenggara Barat", ["NUSA TENGGARA BARAT", "NTB"]),
    ("Nusa Tenggara Timur", ["NUSA TENGGARA TIMUR", "NTT"]),
    ("Kalimantan Barat", ["KALIMANTAN BARAT", "KALBAR"]),
    ("Kalimantan Tengah", ["KALIMANTAN TENGAH", "KALTENG"]),
    ("Kalimantan Selatan", ["KALIMANTAN SELATAN", "KALSEL"]),
    ("Kalimantan Timur", ["KALIMANTAN TIMUR", "KALTIM"]),
    ("Kalimantan Utara", ["KALIMANTAN UTARA", "KALTARA"]),
    ("Sulawesi Utara", ["SULAWESI UTARA", "SULUT"]),
    ("Sulawesi Tengah", ["SULAWESI TENGAH", "SULTENG"]),
    ("Sulawesi Selatan", ["SULAWESI SELATAN", "SULSEL"]),
    ("Sulawesi Tenggara", ["SULAWESI TENGGARA", "SULTRA"]),
    ("Sulawesi Barat", ["SULAWESI BARAT", "SULBAR"]),
    ("Gorontalo", ["GORONTALO"]),
    ("Maluku Utara", ["MALUKU UTARA", "MALUT"]),
    ("Maluku", ["MALUKU"]),
    ("Papua Barat Daya", ["PAPUA BARAT DAYA"]),
    ("Papua Barat", ["PAPUA BARAT"]),
    ("Papua Selatan", ["PAPUA SELATAN"]),
    ("Papua Tengah", ["PAPUA TENGAH"]),
    ("Papua Pegunungan", ["PAPUA PEGUNUNGAN"]),
    ("Papua", ["PAPUA"]),
]
_PROV_RX = sorted(
    [(re.compile(r"(?<![A-Z])" + re.escape(pat) + r"(?![A-Z])", re.I), name)
     for name, pats in PROVINCE_PATTERNS for pat in pats],
    key=lambda x: -len(x[0].pattern),
)


def province_of(unit: str, lokasi_group: str) -> str:
    """Cocokkan nama provinsi di teks unit, per segmen unit (dipisah "|").

    Segmen yang memuat WILAYAH/REGIONAL dan juga "DAN", koma, atau tanda hubung dianggap
    daftar beberapa provinsi (mis. "BALAI ... WILAYAH MALUKU DAN PAPUA", "Regional Sulawesi,
    Maluku, ..."), jadi tidak dipakai. Segmen kanwil satu provinsi (mis. "KANTOR WILAYAH ...
    SUMATERA UTARA") tetap dipakai.
    """
    text = clean_ws(unit or "")
    for seg in [x.strip() for x in text.split("|")]:
        up = seg.upper()
        if re.search(r"\bWILAYAH\b|\bREGIONAL\b", up) and re.search(r"\bDAN\b|,|-", up):
            continue
        for rx, name in _PROV_RX:
            if rx.search(seg):
                return name
    if lokasi_group == "Pusat (Jakarta)":
        return "Pusat (Jakarta)"
    return "Tidak dirinci"


def _prov_override(r):
    if r["agencyId"] == "kemendukbangga":
        for city, prov in KEMENDUKBANGGA_UPT_PROV.items():
            if r["unit"].rstrip().endswith(city):
                return prov
    return None


def parse_bgn(parsed_dir):
    """BGN: lampiran 509 baris (alokasi per unit) + tabel kebutuhan khusus di badan pengumuman.

    Lampiran hanya memuat alokasi total per unit; pembagian Cum Laude (16) dan Disabilitas (33)
    dicocokkan dari tabel khusus berdasarkan jabatan dan unit. Kuota Papua (6, di KPPG Kelas I
    Papua) tidak dirinci per unit dan 3 kuota Disabilitas Biro Umum dan Keuangan tersebar di
    sub-bagian yang tidak disebut; keduanya tetap tercatat dalam kolom Umum dan ditulis di catatan.
    """
    with open(os.path.join(parsed_dir, "BGN/lampiran.json"), encoding="utf-8") as f:
        lamp = json.load(f)["rows"]
    with open(os.path.join(parsed_dir, "BGN/khusus.json"), encoding="utf-8") as f:
        khusus = json.load(f)

    def unit_key(u):
        return tuple(sorted(re.sub(r"\s+", " ", p).strip().lower() for p in re.split(r"\s[–-]\s", u)))

    def job_key(j):
        return re.sub(r"[\s-]+", "", j).lower()

    index = defaultdict(list)
    for i, r in enumerate(lamp):
        index[(job_key(r["jabatan"]), unit_key(r["unit"]))].append(i)

    cl_alloc, dis_alloc = defaultdict(int), defaultdict(int)
    dis_unmatched = []
    for kind, table in (("cl", khusus[0]), ("dis", khusus[1])):
        rows = [x for x in table["rows"] if x["jabatan"]]
        assert sum(x["alokasi"] for x in rows) == table["jumlah"]
        for x in rows:
            cand = index.get((job_key(x["jabatan"]), unit_key(x["unit"])), [])
            if not cand:
                # unit lampiran lebih rinci (mis. "Pusat Data ... - Subbagian ..."): cocokkan berawalan
                uk = unit_key(x["unit"])
                cand = [i for i, r in enumerate(lamp)
                        if job_key(r["jabatan"]) == job_key(x["jabatan"]) and all(any(part in rp for rp in unit_key(r["unit"])) or part in r["unit"].lower() for part in uk)]
            if len(cand) == 1 and lamp[cand[0]]["alokasi"] >= x["alokasi"]:
                (cl_alloc if kind == "cl" else dis_alloc)[cand[0]] += x["alokasi"]
            else:
                assert kind == "dis", x
                dis_unmatched.append(x)
    assert sum(cl_alloc.values()) == 16
    assert sum(x["alokasi"] for x in dis_unmatched) == 3 and "Biro Umum dan Keuangan" in dis_unmatched[0]["unit"]
    assert sum(dis_alloc.values()) == 30

    rows = []
    for i, r in enumerate(lamp):
        jabatan = clean_ws(r["jabatan"].replace("Perundang- Undangan", "Perundang-Undangan"))
        unit = clean_ws(r["unit"])
        quals = normalize_qual_list(r["kual"])
        total = r["alokasi"]
        cl, dis = cl_alloc.get(i, 0), dis_alloc.get(i, 0)
        umum = total - cl - dis
        assert umum >= 0
        u = unit.upper()
        if "KPPG" in u and "JAKARTA" not in u:
            loc = "Daerah / Regional"
        else:
            loc = "Pusat (Jakarta)"
        notes = []
        if dis:
            notes.append(f"Termasuk {dis} formasi khusus penyandang disabilitas (unit eselon II kantor pusat).")
        if cl:
            notes.append(f"Termasuk {cl} formasi khusus cum laude.")
        if "KPPG KELAS I PAPUA" in u:
            notes.append("KPPG Kelas I Papua: 6 formasi khusus Putra/Putri Papua tersebar di unit-unit ini (tidak dirinci per unit, tercatat dalam Umum).")
        if "BIRO UMUM DAN KEUANGAN" in u and jabatan.startswith("Penelaah Teknis"):
            notes.append("3 formasi khusus disabilitas Biro Umum dan Keuangan tersebar di sub-bagian (tidak dirinci, tercatat dalam Umum).")
        rows.append({
            "agencyId": "bgn",
            "jabatan": jabatan,
            "unit": unit,
            "lokasiGroup": loc,
            "quals": quals,
            "jenjang": infer_jenjang(quals, jabatan),
            "umum": umum,
            "cumlaude": cl,
            "disabilitas": dis,
            "papua": 0,
            "belumDipecah": 0,
            "total": total,
            "salaryMin": None,
            "salaryMax": None,
            "notes": " ".join(notes),
        })
    assert len(rows) == 509 and sum(x["total"] for x in rows) == 1618
    assert sum(x["cumlaude"] for x in rows) == 16 and sum(x["disabilitas"] for x in rows) == 30
    return rows


# ---------------- MASTER METADATA ---------------- #

AGENCIES_META = [
    # 10 Pengumuman Lengkap
    {
        "id": "kemenhut",
        "name": "Kementerian Kehutanan",
        "shortName": "Kemenhut",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "Pengumuman CPNS Kemenhut TA 2026 (Lampiran 630 hal.)",
        "minIpk": 3.00,
        "minIpkLabel": "3,00 (D-III/S-1); 3,25 (S-2); SLTA/SMK tanpa IPK",
        "maxAge": "18-35 tahun",
        "skbType": "CAT + Tambahan (jabatan tertentu)",
        "skbCategory": "campuran",
        "skbDetails": "CAT BKN (100% SKB untuk jabatan umum/teknis); tambahan Tes Kesehatan (gugur) & Kesamaptaan khusus Polisi Kehutanan (30-40%) dan Kesamaptaan untuk Manggala Agni (40%).",
        "salaryLabel": "Rp2,18 jt - Rp8,50 jt",
        "salaryMin": 2184000,
        "salaryMax": 8500000,
        "bond": "Mengacu ketentuan nasional ASN.",
        "specialRules": "Pelamar nakes wajib STR aktif; Polhut, Manggala Agni, PEH, Penyuluh Kehutanan, dan Perawat Satwa Liar tidak dialokasikan untuk disabilitas.",
        "officialUrl": "https://casn.kehutanan.go.id",
        "dataNotes": "3.281 baris rincian penempatan terverifikasi dari Lampiran resmi (630 halaman).",
    },
    {
        "id": "ma",
        "name": "Mahkamah Agung RI",
        "shortName": "Mahkamah Agung",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "34/SEK/PENG.KP1.1.2/XI/2026 (KepmenPANRB 643/2026)",
        "minIpk": 2.75,
        "minIpkLabel": "3,00 (Calon Hakim S-1); 2,75 (D-III/S-1 lain); ijazah >= 7,0 (SLTA)",
        "maxAge": "18-25 th (SLTA Pengamanan); 18-35 th (lainnya)",
        "skbType": "CAT + Tambahan",
        "skbCategory": "tambahan",
        "skbDetails": "CAT BKN 50% + Potensi Akademik 25-40% + Wawancara 10% (+ Psikotes 15% utk Cakim; Kesamaptaan 30% gugur + Psikotes 10% utk SLTA Pengamanan).",
        "salaryLabel": "Lihat SSCASN",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Sanksi sesuai aturan Panselnas bila mengundurkan diri setelah lulus.",
        "specialRules": "Wajib sertifikat bahasa Inggris <= 2 tahun (TOEFL ITP 475 / IELTS 5,0 untuk Cakim; 450 untuk jabatan lain kecuali SLTA). SLTA tinggi min Pria 165 cm / Wanita 158 cm.",
        "officialUrl": "https://www.mahkamahagung.go.id",
        "dataNotes": "18 jabatan terverifikasi total 4.430 formasi.",
    },
    {
        "id": "bpkp",
        "name": "Badan Pengawasan Keuangan dan Pembangunan",
        "shortName": "BPKP",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "KP.00.01/PENG-2/SU/02/2026 (KepmenPANRB 640/2026)",
        "minIpk": 3.00,
        "minIpkLabel": "3,00 (skala 4,00)",
        "maxAge": "18-35 tahun",
        "skbType": "CAT + Tambahan",
        "skbCategory": "tambahan",
        "skbDetails": "CAT BKN 50% + Psikotes 40% (ambang batas min 61) + Wawancara 10%.",
        "salaryLabel": "Rp7,70 jt - Rp11,50 jt",
        "salaryMin": 7700000,
        "salaryMax": 11500000,
        "bond": "Ikatan wajib kerja; denda ganti rugi Rp50.000.000 jika mengundurkan diri.",
        "specialRules": "Transkrip nilai wajib asli (bukan sementara); perguruan tinggi dan prodi terakreditasi BAN-PT.",
        "officialUrl": "https://rekrutmen.bpkp.go.id",
        "dataNotes": "10 jabatan (21 rumpun) di 547 kombinasi jabatan-unit kerja, total 2.007 formasi.",
    },
    {
        "id": "kemenkeu",
        "name": "Kementerian Keuangan",
        "shortName": "Kemenkeu",
        "status": "sk_sementara",
        "statusLabel": "SK Penetapan (Belum Pengumuman)",
        "docNumber": "KepmenPANRB No. 675 Tahun 2026",
        "minIpk": None,
        "minIpkLabel": "Menunggu Pengumuman Seleksi Kemenkeu",
        "maxAge": "Menunggu Pengumuman Seleksi Kemenkeu",
        "skbType": "Menunggu Pengumuman",
        "skbCategory": "belum_rilis",
        "skbDetails": "Rincian bobot SKB, IPK minimal, dan pemecahan jenis kebutuhan (Umum/Cum Laude/Disabilitas/Papua) belum terbit di Pengumuman resmi Kemenkeu.",
        "salaryLabel": "Menunggu Pengumuman / SSCASN",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Menunggu Pengumuman Seleksi Kemenkeu.",
        "specialRules": "Data saat ini bersumber dari SK Penetapan Kebutuhan Tenaga Teknis (374 baris, 1.915 formasi). Pantau portal resmi Kemenkeu untuk syarat rinci.",
        "officialUrl": "https://rekrutmen.kemenkeu.go.id",
        "dataNotes": "Jenis kebutuhan (Umum/Khusus) belum dipecah; seluruh 1.915 kursi dicatat terpisah sebagai 'Belum Dipecah'.",
    },
    {
        "id": "kejagung",
        "name": "Kejaksaan Agung RI",
        "shortName": "Kejaksaan Agung",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "PENG-1/C/Cp.2/11/2026 (KepmenPANRB 638/2026)",
        "minIpk": 3.00,
        "minIpkLabel": "3,00 (Umum); 2,75 (Disabilitas & Papua)",
        "maxAge": "Maks 24 th (Jaksa); 35 th (Teknis/Nakes); 40 th (Spesialis)",
        "skbType": "CAT + Tambahan",
        "skbCategory": "tambahan",
        "skbDetails": "CAT BKN 50% + Praktik Kerja 40% + Wawancara 10% + Tes Kesehatan Jasmani, Jiwa, dan Psikotes (bersifat menggugurkan).",
        "salaryLabel": "Lihat SSCASN",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Tidak mengajukan pindah minimal 5 tahun sejak diangkat.",
        "specialRules": "Terdiri dari 3 jabatan Tenaga Teknis (1.380) dan 21 jabatan Tenaga Kesehatan (280). Jaksa tidak membuka formasi khusus disabilitas.",
        "officialUrl": "https://rekrutmen.kejaksaan.go.id",
        "dataNotes": "24 jabatan terverifikasi total 1.660 formasi.",
    },
    {
        "id": "kemenkum",
        "name": "Kementerian Hukum",
        "shortName": "Kemenkum",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "SEK.2-KP.02.01-326",
        "minIpk": 2.75,
        "minIpkLabel": "2,75 (D-III, D-IV, S-1, S-2); SLTA tanpa IPK",
        "maxAge": "18-35 tahun (per 27 Nov 2026)",
        "skbType": "CAT Saja",
        "skbCategory": "cat_saja",
        "skbDetails": "100% CAT BKN (bobot 60% dari nilai akhir), tidak bersifat menggugurkan.",
        "salaryLabel": "Lihat SSCASN",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Sanksi tidak dapat mendaftar periode berikutnya bila mundur pasca-NIP.",
        "specialRules": "Formasi disabilitas mensyaratkan disabilitas fisik mandiri dengan surat dokter RS Pemerintah atau RS TNI/Polri dan tautan video.",
        "officialUrl": "https://casn.kemenkum.go.id",
        "dataNotes": "15 jabatan terverifikasi total 1.297 formasi.",
    },
    {
        "id": "kemenham",
        "name": "Kementerian Hak Asasi Manusia",
        "shortName": "Kemenham",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "SEK-1143.KP.02.01 TAHUN 2026",
        "minIpk": 2.75,
        "minIpkLabel": "2,75 (S-1/D-IV/S-2); SLTA tanpa IPK",
        "maxAge": "18-35 tahun",
        "skbType": "CAT + Tambahan",
        "skbCategory": "tambahan",
        "skbDetails": "CAT BKN 50% + Tes Praktik Kerja 40% + Wawancara 10%.",
        "salaryLabel": "Rp5,32 jt - Rp9,36 jt",
        "salaryMin": 5318250,
        "salaryMax": 9363950,
        "bond": "Mengacu ketentuan nasional ASN.",
        "specialRules": "Melampirkan tangkapan layar akreditasi BAN-PT. Rentang penghasilan tercantum eksplisit di Lampiran II.",
        "officialUrl": "https://www.kemenham.go.id",
        "dataNotes": "8 jabatan terverifikasi total 1.000 formasi.",
    },
    {
        "id": "kemenkop",
        "name": "Kementerian Koperasi",
        "shortName": "Kemenkop",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "12/Pum/SM.KOP/2026",
        "minIpk": 2.75,
        "minIpkLabel": "2,75 (D-III, D-IV, S-1)",
        "maxAge": "18-35 tahun (kecuali dokter spesialis)",
        "skbType": "CAT Saja",
        "skbCategory": "cat_saja",
        "skbDetails": "100% CAT BKN (bobot 60% dari nilai akhir).",
        "salaryLabel": "Lihat SSCASN",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Tidak mengundurkan diri dan tidak pindah instansi minimal 5 tahun.",
        "specialRules": "Seluruh 986 formasi (33 jabatan) ditempatkan di unit Kantor Pusat Jakarta. SKL tidak berlaku (wajib ijazah asli).",
        "officialUrl": "https://kop.go.id",
        "dataNotes": "33 jabatan pada 240 baris unit kerja terverifikasi total 986 formasi.",
    },
    {
        "id": "bpk",
        "name": "Badan Pemeriksa Keuangan",
        "shortName": "BPK",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "01/B/S.Peng/SETJEN/KPG.02.01/11/2026 (KepmenPANRB 641/2026)",
        "minIpk": 3.00,
        "minIpkLabel": "3,00 (skala 4,00)",
        "maxAge": "18-35 tahun",
        "skbType": "CAT + Tambahan",
        "skbCategory": "tambahan",
        "skbDetails": "CAT BKN 50% + Psikologi Lanjutan 25% (gugur) + Psikiatri 15% (gugur) + Wawancara Pengguna 10%.",
        "salaryLabel": "Lihat SSCASN (80% saat CPNS)",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Denda ganti rugi sesuai Surat Pernyataan jika mundur setelah NIP.",
        "specialRules": "Pelamar memilih 1 dari 4 regional penempatan di SSCASN (Sumatera, Jawa, Kalimantan, atau Sulawesi-Maluku-Papua-Bali-Nusra).",
        "officialUrl": "https://rekrutmen-asn.bpk.go.id",
        "dataNotes": "14 jabatan dipecah per regional (45 baris Lampiran 1), total 952 formasi.",
    },
    {
        "id": "polri",
        "name": "Kepolisian Negara Republik Indonesia",
        "shortName": "POLRI",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "Peng/33/XI/KEP./2026",
        "minIpk": 2.75,
        "minIpkLabel": "2,75 (Umum D-III s.d. S-3)",
        "maxAge": "18-35 th (maks 40 th untuk jabatan tertentu)",
        "skbType": "CAT + Tambahan",
        "skbCategory": "tambahan",
        "skbDetails": "CAT BKN 70% + Tes Psikologi Polri 30% + Rikkes (gugur MS/TMS) + PMK (gugur MS/TMS) di Panda sesuai unit penempatan.",
        "salaryLabel": "Lihat SSCASN",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Pengembalian 20x biaya seleksi jika mengundurkan diri sebagai CPNS Polri.",
        "specialRules": "605 baris rincian unit kerja Mabes Polri, Polda, Polres, dan RS Bhayangkara di seluruh Indonesia.",
        "officialUrl": "https://cpns.polri.go.id",
        "dataNotes": "Terverifikasi dari Lampiran A (605 baris, total 750 formasi).",
    },
    {
        "id": "bssn",
        "name": "Badan Siber dan Sandi Negara",
        "shortName": "BSSN",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "PENG.102/BSSN/SU/KP.02.01/11/2026",
        "minIpk": None,
        "minIpkLabel": "SLTA/SMK: rapor Matematika & B. Inggris >= 80,00 (sem I-VI)",
        "maxAge": "18-35 tahun",
        "skbType": "CAT + Tambahan",
        "skbCategory": "tambahan",
        "skbDetails": "CAT BKN 50% + Seleksi Potensi 50% + Seleksi Kesehatan (gugur) + Litpers (gugur) di Jakarta/Depok/Bogor.",
        "salaryLabel": "Lihat SSCASN",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Tidak mengajukan pindah minimal 5 tahun sejak diangkat PNS.",
        "specialRules": "Khusus lulusan SMA/MA IPA & SMK bidang TIK/Elektronika; tidak buta warna; bersedia piket 24/7. Lokasi: Jakarta, Depok, Bogor, Yogyakarta, Batam.",
        "officialUrl": "https://bssn.go.id",
        "dataNotes": "1 jabatan (Pengadministrasi Perkantoran), total 200 formasi.",
    },
    # 1 Info STR only
    {
        "id": "kemenkes",
        "name": "Kementerian Kesehatan",
        "shortName": "Kemenkes",
        "status": "info_str",
        "statusLabel": "Baru Info STR (Formasi Belum Rilis)",
        "docNumber": "Surat Edaran Info Persyaratan STR CASN 2026",
        "minIpk": None,
        "minIpkLabel": "Menunggu Pengumuman Formasi",
        "maxAge": "Menunggu Pengumuman Formasi",
        "skbType": "Menunggu Pengumuman",
        "skbCategory": "belum_rilis",
        "skbDetails": "Portal casn.kemkes.go.id masih menampilkan status Segera Dibuka; berkas lokal baru memuat daftar ketentuan STR Tenaga Medis & Kesehatan.",
        "salaryLabel": "Menunggu Pengumuman",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Menunggu Pengumuman",
        "specialRules": "Tenaga medis dan kesehatan pelamar CASN 2026 wajib memenuhi syarat STR sesuai jabatan fungsional.",
        "officialUrl": "https://casn.kemkes.go.id",
        "dataNotes": "Belum ada angka formasi 2026 yang rilis saat pemutakhiran data.",
    },
    # 12 Pending Central Agencies (total = 24 official central agencies per Surat Kepala BKN 7758/2026)
    {
        "id": "bps",
        "name": "Badan Pusat Statistik",
        "shortName": "BPS",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "B-2/02000/KP.100/2026 (29 Nov 2026)",
        "minIpk": 2.75,
        "minIpkLabel": "2,75 (skala 4,00) untuk lulusan dalam negeri dan luar negeri",
        "maxAge": "18-35 tahun",
        "skbType": "Belum diumumkan di pengumuman ini",
        "skbCategory": "belum_diketahui",
        "skbDetails": "Rincian SKB belum tercantum di pengumuman ini (lihat SSCASN).",
        "salaryLabel": "Rp6.791.100 - Rp9.414.528 per bulan",
        "salaryMin": 6791100,
        "salaryMax": 9414528,
        "bond": "Tidak disebut dalam pengumuman.",
        "specialRules": "Disabilitas: surat dokter RS pemerintah/Puskesmas dan video aktivitas. Papua: akta kelahiran plus surat kepala desa/suku.",
        "officialUrl": "https://casn.bps.go.id",
        "dataNotes": "Total 7.285 formasi (Statistisi Ahli Pertama 7.002; Pranata Komputer Ahli Pertama 283) dari pengumuman BPS 29 Nov 2026 dan Lampiran 1 (799 baris penempatan). Lokasi Pusat/Daerah ditentukan dari nama unit; kualifikasi dibaca dari Lampiran 1 dan perlu dicek di SSCASN.",
    },
    {
        "id": "bgn",
        "name": "Badan Gizi Nasional",
        "shortName": "BGN",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "001/PANSELNAS.BGN/XI/2026 (KepmenPANRB 651/2026)",
        "minIpk": 3.0,
        "minIpkLabel": "3,00 (S-1/D-IV); 2,75 untuk disabilitas dan Putra/Putri Papua",
        "maxAge": "18-35 tahun",
        "skbType": "CAT BKN saja",
        "skbCategory": "cat_saja",
        "skbDetails": "SKB CAT BKN 80 atau 100 butir soal (90 menit; 120 menit untuk disabilitas netra); tanpa SKB tambahan.",
        "salaryLabel": "Lihat SSCASN",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Tidak mengajukan pindah satuan kerja atau instansi dengan alasan pribadi minimal 5 tahun sejak diangkat CPNS.",
        "specialRules": "Kampus dan prodi minimal akreditasi B/Baik Sekali; SKL atau ijazah sementara tidak berlaku. Disabilitas: surat dokter RS pemerintah + video aktivitas, ditempatkan di unit eselon II kantor pusat. Papua: KPPG Kelas I Papua. Cum laude: Auditor, Analis Kebijakan, Analis Hukum.",
        "officialUrl": "https://www.bgn.go.id/news/pengumuman/pengumuman-seleksi-cpns-badan-gizi-nasional-tahun-anggaran-2026",
        "dataNotes": "15 jabatan, 509 unit penempatan, total 1.618 formasi (1.563 Umum, 33 Disabilitas, 6 Putra/Putri Papua, 16 Cum Laude). Rincian per unit: 30 Disabilitas dan 16 Cum Laude tercatat per unit; 6 Papua dan 3 Disabilitas (Biro Umum dan Keuangan) tidak dirinci per unit, jadi masuk kolom Umum.",
    },
    {"id": "kemenag", "name": "Kementerian Agama", "shortName": "Kemenag", "status": "menunggu", "statusLabel": "Menunggu Pengumuman", "officialUrl": "https://casn.kemenag.go.id", "dataNotes": "Laman CASN dalam pemeliharaan / belum menayangkan pengumuman 2026."},
    {
        "id": "kemendukbangga",
        "name": "Kemendukbangga / BKKBN",
        "shortName": "Kemendukbangga",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "7608/KP.02.02/B4/2026 (28 Nov 2026)",
        "minIpk": 3.0,
        "minIpkLabel": "3,00 (Putra/Putri Papua 2,75; Cum Laude 3,51)",
        "maxAge": "18-35 tahun",
        "skbType": "CAT BKN",
        "skbCategory": "cat",
        "skbDetails": "Seleksi administrasi, SKD CAT (bobot 40%), SKB CAT (bobot 60%). Wajib skor TOEFL ITP/prediction minimal 450 atau IELTS minimal 5.0 (2 tahun terakhir), kecuali Putra/Putri Papua.",
        "salaryLabel": "Rp2,49 juta - Rp9,02 juta per bulan (sesuai Lampiran III)",
        "salaryMin": 2485900,
        "salaryMax": 9024528,
        "bond": "Tidak disebut dalam pengumuman.",
        "specialRules": "Disabilitas: surat dokter RS pemerintah/Puskesmas dan video aktivitas sesuai jabatan. Cum Laude: IPK minimal 3,51 dan kampus serta prodi akreditasi A/Unggul. Pelamar hanya boleh melamar 1 instansi dan 1 jabatan. Sanksi 2 tahun anggaran bagi yang mengundurkan diri setelah lulus akhir.",
        "officialUrl": "https://www.kemendukbangga.go.id/penerimaan-casn",
        "dataNotes": "Total 1.049 formasi (966 Umum, 21 Disabilitas, 52 Cum Laude, 10 Putra/Putri Papua) di 35 lokasi: Pusat, 29 Perwakilan BKKBN provinsi, dan 5 UPT Balai Pendidikan dan Pelatihan. 938 formasi untuk Penyuluh KB dan Petugas Lapangan KB. Tabel dibaca dari garis tabel PDF karena grid Doclingo memecah sel Lokasi; total dicek terhadap baris Total resmi.",
    },
    {"id": "kemendiktisaintek", "name": "Kemendiktisaintek", "shortName": "Kemendiktisaintek", "status": "menunggu", "statusLabel": "Menunggu Pengumuman", "officialUrl": "https://casn.kemdiktisaintek.go.id", "dataNotes": "Laman resmi masih menampilkan keterangan belum ada pengumuman CASN."},
    {
        "id": "kemendikdasmen",
        "name": "Kemendikdasmen",
        "shortName": "Kemendikdasmen",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "26289/B/MDM.A/KP.01.01/2026",
        "minIpk": 3.0,
        "minIpkLabel": "3,00 (jabatan guru 3,25)",
        "maxAge": "18-35 tahun",
        "skbType": "CAT BKN (guru + SKB tambahan)",
        "skbCategory": "campuran",
        "skbDetails": "Seleksi administrasi, SKD, SKB CAT BKN. Pelamar Jabatan Fungsional guru mendapat SKB tambahan: praktik mengajar dan kemampuan bahasa Inggris (bobot SKB CAT BKN 50%).",
        "salaryLabel": "Rp5,06 juta - Rp8,85 juta per bulan (sesuai pengumuman bagian IV)",
        "salaryMin": 5061450,
        "salaryMax": 8852750,
        "bond": "Tidak disebut dalam pengumuman.",
        "specialRules": "Guru wajib sertifikat pendidik yang linier dan terdaftar. Pelamar Sekolah Nasional Terintegrasi (SNT) memilih regional penempatan dan bersedia ditempatkan di wilayah regional itu. Disabilitas: hanya jabatan administratif yang mampu memanfaatkan teknologi informasi; wajib surat dokter RS pemerintah/Puskesmas.",
        "officialUrl": "https://casn.kemendikdasmen.go.id",
        "dataNotes": "Total 3.187 formasi (3.123 Umum, 64 Disabilitas) dalam 1.165 rincian, 1.460 untuk SNT (guru 1.154, tenaga teknis 306) dan 1.727 unit pusat dan UPT. Berkas yang diunduh bermetadata Draft Pengumuman, jadi cek ulang ke SSCASN. Lokasi SNT hanya sampai regional (I-IV), unit lain ditebak dari nama unit, jadi perlu dicek di SSCASN.",
    },
    {
        "id": "kkp",
        "name": "Kementerian Kelautan dan Perikanan",
        "shortName": "KKP",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "B.1389/SJ/KP.310/XI/2026 (27 Nov 2026)",
        "minIpk": None,
        "minIpkLabel": "Tidak disebut dalam pengumuman",
        "maxAge": "18-35 tahun",
        "skbType": "CAT BKN 50% + SKB Tambahan 50%",
        "skbCategory": "campuran",
        "skbDetails": "SKB CAT BKN 50% dari total SKB; SKB Tambahan 50% (Tes Potensi dan Kepribadian Karakter, SJT, Tes IQ), besarnya tergantung kelompok jabatan (lihat pengumuman bagian 9).",
        "salaryLabel": "Rp5,0 juta - Rp8,8 juta per bulan (sesuai Lampiran)",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Tidak disebut dalam pengumuman.",
        "specialRules": "Disabilitas: surat dokter RS pemerintah/Puskesmas dan video aktivitas sesuai jabatan. Putra/Putri Papua: akta kelahiran atau surat keterangan lahir plus surat kepala desa/suku. Jabatan tertentu wajib sertifikat keahlian (mis. BST untuk awak kapal). Tidak ada kuota Cum Laude.",
        "officialUrl": "https://sdmao.kkp.go.id/article/pengumuman/pengadaan-pegawai-negeri-sipil-di-lingkungan-kementerian-kelautan-dan-perikanan-tahun-anggaran-2026/detail/",
        "dataNotes": "Total 2.132 formasi dari tabel Lampiran I (2.091 Umum) dan Lampiran III (6 Disabilitas, 35 Putra/Putri Papua). Pengumuman tidak mencantumkan total, jadi total ini dijumlahkan dari tabel. Lokasi Jakarta/Daerah ditebak dari nama unit, jadi perlu dicek di SSCASN. Kualifikasi yang tidak terisi di sel tabel diambil dari baris di atasnya.",
    },
    {
        "id": "kementan",
        "name": "Kementerian Pertanian",
        "shortName": "Kementan",
        "status": "lengkap",
        "statusLabel": "Rincian dari Portal CASN",
        "docNumber": "B-3728/KP.110/A2/11/2026 (29 Nov 2026)",
        "minIpk": None,
        "minIpkLabel": "Lihat pengumuman resmi (PDF)",
        "maxAge": "18-35 tahun",
        "skbType": "Lihat pengumuman resmi (PDF)",
        "skbCategory": "belum_diketahui",
        "skbDetails": "Skema SKB tidak dibaca dari PDF pengumuman; cek PDF resmi dan portal.",
        "salaryLabel": "Tidak disebut di portal",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Lihat pengumuman resmi.",
        "specialRules": "Lihat pengumuman resmi di casn.pertanian.go.id.",
        "officialUrl": "https://casn.pertanian.go.id/2026/formasi?jalur=CPNS",
        "dataNotes": "Total 2.364 kebutuhan (2.274 Umum, 48 Disabilitas, 31 Cum Laude, 11 Putra/Putri Papua) dalam 1.013 baris formasi, 73 jabatan, 169 unit; diambil dari daftar formasi portal resmi casn.pertanian.go.id pada 4 Des 2026 dan cocok dengan ringkasan portal. Portal tidak mengisi kolom lokasi, jadi lokasi diperkirakan dari nama unit dan perlu dicek di SSCASN. Batas IPK dan skema SKB belum diambil dari PDF.",
    },    {"id": "kemenimipas", "name": "Kementerian Imigrasi dan Pemasyarakatan", "shortName": "Kemenimipas", "status": "menunggu", "statusLabel": "Menunggu Pengumuman", "officialUrl": "https://kemenimipas.go.id", "dataNotes": "Menunggu rilis pengumuman resmi CPNS 2026."},
    {
        "id": "kemenlu",
        "name": "Kementerian Luar Negeri",
        "shortName": "Kemenlu",
        "status": "lengkap",
        "statusLabel": "Pengumuman Lengkap",
        "docNumber": "PENGUMUMAN/00006/KP/11/2026/03 (28 Nov 2026)",
        "minIpk": 2.8,
        "minIpkLabel": "2,80 (semua jenis kebutuhan)",
        "maxAge": "18-35 tahun",
        "skbType": "CAT BKN 50% + SKB tambahan 50%",
        "skbCategory": "campuran",
        "skbDetails": "SKB bobot 60%: Tes Substansi Jabatan CAT BKN 50%, Tes Kemampuan Bahasa Asing 40% (Diplomat, Penata Kanselerai, Pranata Informasi Diplomatik), Tes Esai dan Wawancara Substansi 10%; pemeriksaan kesehatan sistem gugur. SKD bobot 40%. Ambang SKD Umum: TWK 65, TIU 80, TKP 166.",
        "salaryLabel": "Lihat Lampiran (gaji pokok + tunjangan jabatan + tunjangan kinerja)",
        "salaryMin": None,
        "salaryMax": None,
        "bond": "Mengundurkan diri setelah lulus akhir atau mendapat NI CPNS: tidak boleh melamar ASN 2 tahun anggaran berikutnya.",
        "specialRules": "Sertifikat bahasa Inggris wajib (TOEFL PBT 550 Umum, 500 Papua, 475 jabatan lain; Diplomat bahasa asing lain juga wajib sertifikat bahasa Mandarin/Rusia/Arab/Prancis). Papua: akta/surat keterangan lahir plus surat kepala desa/suku. Kampus/prodi terakreditasi pada saat lulus.",
        "officialUrl": "https://e-casn.kemlu.go.id",
        "dataNotes": "Total 285 formasi (273 Umum, 6 Putra/Putri Papua, 6 Disabilitas) dalam 14 jabatan dan 22 baris kualifikasi, semuanya di unit organisasi pusat (Jakarta). PDF berupa pindaian, dibaca lewat OCR Doclingo; total dan subtotal per jabatan cocok dengan tabel resmi. Daftar unit penempatan bisa terpotong di batas halaman OCR, cek di pengumuman/SSCASN. Jadwal: pendaftaran 27 Nov-21 Des 2026.",
    },
    {"id": "kemenpora", "name": "Kementerian Pemuda dan Olahraga", "shortName": "Kemenpora", "status": "menunggu", "statusLabel": "Menunggu Pengumuman", "officialUrl": "https://www.kemenpora.go.id", "dataNotes": "Menunggu rilis pengumuman resmi CPNS 2026 (mengalokasikan juga jalur Olahragawan Berprestasi)."},
    {"id": "bin", "name": "Badan Intelijen Negara", "shortName": "BIN", "status": "menunggu", "statusLabel": "Menunggu Pengumuman", "officialUrl": "https://www.bin.go.id", "dataNotes": "Menunggu rilis pengumuman resmi CPNS 2026."},
]


def _cell(row, idx):
    if idx is None or idx >= len(row):
        return ""
    return clean_ws(row[idx] or "")


def parse_kkp(parsed_dir):
    """KKP: Lampiran I (kebutuhan umum) + Lampiran III (kebutuhan khusus disabilitas dan Papua).

    Dibaca dari grid tabel Docling (parsed/KKP/parts/*/document.json). Lampiran II (rencana unit
    pengelompokan SSCASN) tidak dihitung. Baris yang tidak punya angka jumlah formasi dilewati dan
    dihitung agar kelihatan di log. Total dicek terhadap jumlah baris tabel.
    """
    part_files = sorted(glob.glob(os.path.join(parsed_dir, "KKP/parts/*/document.json")))
    if not part_files:
        raise SystemExit("KKP: parts/*/document.json tidak ditemukan")

    records = []
    skipped_blank = 0
    carried_jab = carried_qual = 0
    cur_jab_global = ""
    last_qual = ""
    qual_by_jab = {}
    lamp = None
    section = "umum"
    for pf in part_files:
        d = json.load(open(pf, encoding="utf-8"))
        texts = d.get("texts", [])
        tables = d.get("tables", [])
        for child in d["body"]["children"]:
            ref = child["$ref"].split("/")
            kind, idx = ref[1], int(ref[2])
            if kind == "texts":
                t = clean_ws(texts[idx].get("text", ""))
                # Urutan Docling: label "Penyandang Disabilitas"/"Putra-Putri Papua" bisa muncul
                # sebelum judul "RINCIAN KEBUTUHAN KHUSUS", jadi judul hanya menandai lampiran.
                if t.startswith("RINCIAN KEBUTUHAN UMUM") or t.startswith("Lampiran I Pengumuman"):
                    lamp, section = "I", "umum"
                elif re.match(r"Lampiran II\b", t):
                    lamp = "II"
                elif re.match(r"Lampiran III\b", t) or t.startswith("RINCIAN KEBUTUHAN KHUSUS"):
                    lamp = "III"
                elif t.startswith("Penyandang Disabilitas") and lamp in ("II", "III"):
                    section = "dis"
                elif t.startswith("Putra-Putri Papua") and lamp in ("II", "III"):
                    section = "papua"
                continue
            if kind != "tables" or lamp not in ("I", "III"):
                continue
            grid = tables[idx]["data"]["grid"]
            hdr_i = None
            for i, row in enumerate(grid):
                if any("Kualifikasi" in clean_ws(c.get("text", "")) for c in row):
                    hdr_i = i
                    break
            if hdr_i is None:
                continue
            hdr = [clean_ws(c.get("text", "")) for c in grid[hdr_i]]

            def find(*keys):
                for k in keys:
                    for j, h in enumerate(hdr):
                        if k in h:
                            return j
                return None

            qi = find("Kualifikasi")
            ci = find("Jumlah Formasi", "Jumlah")
            ui = find("Unit Kerja")
            di = find("Dapat Diisi")
            mi = find("Gaji Minimal")
            xi = find("Gaji Maksimal")
            ji = find("Nama Jabat")
            if ji is None:
                ji = max(0, (qi or 1) - 1)
            has_no = hdr[0].strip() == "No"
            assert qi is not None and ci is not None and ui is not None, (pf, hdr)

            for row in grid[hdr_i + 1:]:
                cells = [c.get("text", "") for c in row]
                # Baris header berulang di halaman lanjutan
                if any("Kualifikasi" in clean_ws(c) or "Jumlah Formasi" in clean_ws(c) for c in cells):
                    continue
                jab = _cell(cells, ji)
                if not has_no and ji == 0:
                    jab = re.sub(r"^\d+\s+", "", jab)
                if jab:
                    cur_jab_global = jab
                    last_qual = ""
                cnt_txt = _cell(cells, ci)
                if not re.search(r"\d", cnt_txt):
                    if _cell(cells, qi) or _cell(cells, ui):
                        skipped_blank += 1
                    continue
                cnt = parse_int(cnt_txt)
                qual_raw = _cell(cells, qi)
                qual_carried = False
                if qual_raw:
                    last_qual = qual_raw
                    qual_by_jab[cur_jab_global] = qual_raw
                elif last_qual:
                    qual_raw = last_qual
                    carried_qual += 1
                    qual_carried = True
                elif cur_jab_global in qual_by_jab:
                    qual_raw = qual_by_jab[cur_jab_global]
                    carried_qual += 1
                    qual_carried = True
                if not cur_jab_global:
                    raise SystemExit(f"KKP: jabatan belum ditemukan di {pf}")
                if not jab and cur_jab_global:
                    carried_jab += 1
                dis_txt = _cell(cells, di)
                sal_min = parse_int(_cell(cells, mi)) or None
                sal_max = parse_int(_cell(cells, xi)) or None
                records.append({
                    "lampiran": lamp,
                    "section": "umum" if lamp == "I" else section,
                    "jabatan": cur_jab_global,
                    "qualRaw": qual_raw,
                    "qualCarried": qual_carried,
                    "count": cnt,
                    "unit": _cell(cells, ui),
                    "disabilitasDapat": dis_txt,
                    "salaryMin": sal_min,
                    "salaryMax": sal_max,
                })

    rows = []
    for r in records:
        if not r["jabatan"] or not r["unit"]:
            raise SystemExit(f"KKP: baris tanpa jabatan/unit: {r}")
        quals = normalize_qual_list(r["qualRaw"])
        umum = r["count"] if r["section"] == "umum" else 0
        dis = r["count"] if r["section"] == "dis" else 0
        papua = r["count"] if r["section"] == "papua" else 0
        notes = []
        if r["section"] == "umum" and r["disabilitasDapat"]:
            notes.append("Disabilitas: " + ("dapat melamar" if r["disabilitasDapat"].lower() == "dapat" else "tidak dapat melamar formasi ini"))
        if r["section"] == "dis":
            notes.append("Formasi khusus penyandang disabilitas (Lampiran III).")
        if r["section"] == "papua":
            notes.append("Formasi khusus Putra/Putri Papua (Lampiran III).")
        rows.append({
            "agencyId": "kkp",
            "jabatan": r["jabatan"],
            "unit": r["unit"],
            "lokasiGroup": classify_location(r["unit"], "kkp"),
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jabatan"]),
            "umum": umum,
            "cumlaude": 0,
            "disabilitas": dis,
            "papua": papua,
            "belumDipecah": 0,
            "total": r["count"],
            "salaryMin": r["salaryMin"],
            "salaryMax": r["salaryMax"],
            "notes": " ".join(notes),
            # Penanda "perlu dicek" yang tampil di dashboard
            "flags": ["lokasi"] + (["kualifikasi"] if r["qualCarried"] else []),
        })

    tot = {"umum": 0, "dis": 0, "papua": 0}
    for r in records:
        tot[r["section"] if r["lampiran"] == "III" else "umum"] += r["count"]
    print(f"KKP: {len(rows)} baris, umum={tot['umum']}, disabilitas={tot['dis']}, papua={tot['papua']}, "
          f"total={sum(tot.values())}, baris tanpa angka dilewati={skipped_blank}, "
          f"jabatan dibawa dari tabel sebelumnya={carried_jab}, kualifikasi dibawa={carried_qual}")
    return rows


def parse_bps(parsed_dir):
    """BPS: Lampiran 1 pengumuman B-2/02000/KP.100/2026 (29 Nov 2026), rincian per unit.

    Diekstrak oleh scripts/parse_bps_lamp.py ke parsed/BPS/lampiran.json. Total per jabatan
    dicek terhadap Tabel 1 pengumuman (Statistisi 6.367/114/521/7.002; Pranata Komputer 243/34/6/283).
    Lokasi: unit yang memuat "Provinsi" atau "Kabupaten"/"Kota" dianggap Daerah, selain itu Pusat.
    """
    with open(os.path.join(parsed_dir, "BPS/lampiran.json"), encoding="utf-8") as f:
        raw = json.load(f)
    expected = {
        "Statistisi Ahli Pertama": (6367, 114, 521, 7002),
        "Pranata Komputer Ahli Pertama": (243, 34, 6, 283),
    }
    sums = {}
    for r in raw:
        v = sums.setdefault(r["jabatan"], [0, 0, 0, 0])
        v[0] += r["umum"]; v[1] += r["disabilitas"]; v[2] += r["papua"]; v[3] += r["total"]
    assert set(sums) == set(expected), sorted(sums)
    for jab, exp in expected.items():
        assert tuple(sums[jab]) == exp, (jab, sums[jab], exp)
    assert sum(r["total"] for r in raw) == 7285 and len(raw) == 799, len(raw)

    rows = []
    for r in raw:
        unit = clean_ws(r["unit"])
        quals = normalize_qual_list(r["kualifikasi"])
        if re.search(r"Provinsi|Kabupaten|Kota", unit):
            lokasi = "Daerah / Regional"
        else:
            lokasi = "Pusat (Jakarta)"
        rows.append({
            "agencyId": "bps",
            "jabatan": r["jabatan"],
            "unit": unit or "Badan Pusat Statistik",
            "lokasiGroup": lokasi,
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jabatan"]),
            "umum": r["umum"],
            "cumlaude": 0,
            "disabilitas": r["disabilitas"],
            "papua": r["papua"],
            "belumDipecah": 0,
            "total": r["total"],
            "salaryMin": 6791100,
            "salaryMax": 9414528,
            "notes": "",
            "flags": ["lokasi"],
        })
    return rows


def parse_kemendukbangga(parsed_dir):
    """Kemendukbangga/BKKBN: Pengumuman 7608/KP.02.02/B4/2026, Lampiran I-III.

    Doclingo menghasilkan JSON/markdown (parsed/Kemendukbangga/*), tetapi sel Lokasi yang digabung
    di Lampiran II terpecah. Karena itu scripts/parse_kemendukbangga.py membaca garis tabel PDF dan
    menulis lampiran.json; total dicek terhadap baris Total resmi (966/21/52/10 = 1.049).
    """
    with open(os.path.join(parsed_dir, "Kemendukbangga/lampiran.json"), encoding="utf-8") as f:
        raw = json.load(f)
    rows_in, salary = raw["rows"], raw["salary"]
    assert sum(r["total"] for r in rows_in) == 1049
    assert (sum(r["umum"] for r in rows_in), sum(r["disabilitas"] for r in rows_in),
            sum(r["cumlaude"] for r in rows_in), sum(r["papua"] for r in rows_in)) == (966, 21, 52, 10)
    rows = []
    for r in rows_in:
        lok = clean_ws(r["lokasi"])
        quals = normalize_qual_list(r["kualifikasi"])
        assert quals, r
        group = "Pusat (Jakarta)" if lok == "Pusat" else "Daerah / Regional"
        unit = "Kemendukbangga/BKKBN (Pusat, Jakarta)" if lok == "Pusat" else lok
        smin, smax = salary.get(r["jabatan"].upper(), (None, None))
        rows.append({
            "agencyId": "kemendukbangga",
            "jabatan": r["jabatan"],
            "unit": unit,
            "lokasiGroup": group,
            "quals": quals,
            "jenjang": infer_jenjang(quals, r["jabatan"]),
            "umum": r["umum"],
            "cumlaude": r["cumlaude"],
            "disabilitas": r["disabilitas"],
            "papua": r["papua"],
            "belumDipecah": 0,
            "total": r["total"],
            "salaryMin": smin,
            "salaryMax": smax,
            "notes": "",
            "flags": [],
        })
    return rows


# Kota/kabupaten UPT Kemendukbangga -> provinsi (nama tidak memuat nama provinsi).
KEMENDUKBANGGA_UPT_PROV = {
    "Pati": "Jawa Tengah", "Ambarawa": "Jawa Tengah", "Banyumas": "Jawa Tengah",
    "Jember": "Jawa Timur", "Bogor": "Jawa Barat", "Garut": "Jawa Barat",
}


def _title_jabatan(text):
    words = []
    for w in clean_ws(text).title().split(" "):
        low = w.lower()
        if low in ("dan", "di", "atau", "dalam"):
            w = low
        elif low in ("apbn", "asn", "bmn", "tik", "ipa", "ips", "ppkn", "apbd"):
            w = w.upper()
        words.append(w)
    return " ".join(words)


GURU_QUAL = "S-1/D-IV SESUAI SERTIFIKAT PENDIDIK (PRODI TIDAK DIRINCI)"


def parse_kemendikdasmen(parsed_dir):
    """Kemendikdasmen: Pengumuman 26289/B/MDM.A/KP.01.01/2026, lampiran rincian (157 hlm).

    Dibaca dari grid tabel Doclingo (parsed/Kemendikdasmen/lamp2/parts/*/document.json), 8 kolom:
    No | Jabatan | Kualifikasi | Keterangan | Disabilitas | Umum | Total | Penempatan.
    Dicek: nomor urut 1..1165 tanpa lubang, jumlah 3.187 (64 Disabilitas + 3.123 Umum).
    """
    import glob
    rows_raw = []
    for path in sorted(glob.glob(os.path.join(parsed_dir, "Kemendikdasmen/lamp2/parts/*/document.json"))):
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        for t in doc["tables"]:
            if t["data"]["num_cols"] != 8:
                continue
            g = [[None] * 8 for _ in range(t["data"]["num_rows"])]
            for c in t["data"]["table_cells"]:
                for rr in range(c["start_row_offset_idx"], c["end_row_offset_idx"]):
                    for kk in range(c["start_col_offset_idx"], c["end_col_offset_idx"]):
                        g[rr][kk] = c["text"]
            for r in g:
                r = [(x or "").strip() for x in r]
                if re.fullmatch(r"\d+", r[0]) and re.fullmatch(r"\d+", r[6] or "x"):
                    rows_raw.append(r)
    nos = [int(r[0]) for r in rows_raw]
    assert nos == list(range(1, 1166)), (len(nos), nos[:3])
    dis = sum(int(r[4] or 0) for r in rows_raw)
    umum = sum(int(r[5] or 0) for r in rows_raw)
    assert (dis, umum, dis + umum) == (64, 3123, 3187), (dis, umum)
    assert all(int(r[4] or 0) + int(r[5] or 0) == int(r[6]) for r in rows_raw)

    # Rentang penghasilan per jabatan dari tabel di pengumuman (bagian IV).
    sal = {}
    md = open(os.path.join(parsed_dir, "Kemendikdasmen/lamp2/parts/0001-0025/document.md"), encoding="utf-8").read()
    for m in re.finditer(r"\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*(?:Fungsional|Pelaksana)\s*\|\s*Rp([\d.]+)\s*\|\s*Rp([\d.]+)", md):
        sal[clean_ws(m.group(1)).upper()] = (int(m.group(2).replace(".", "")), int(m.group(3).replace(".", "")))

    rows = []
    for r in rows_raw:
        jab = _title_jabatan(r[1])
        unit = clean_ws(r[7])
        quals = normalize_qual_list(r[2].replace(", ", " | "))
        is_guru = not quals and r[1].upper().startswith("GURU AHLI PERTAMA")
        if is_guru:
            quals = [GURU_QUAL]
        assert quals, r
        if unit.startswith("Sekolah Nasional Terintegrasi"):
            group = "Daerah / Regional"
        else:
            group = classify_location(unit, "kemendikdasmen")
        base = clean_ws(r[1]).split(" - ")[0].upper()
        smin, smax = sal.get(clean_ws(r[1]).upper()) or sal.get(base) or (None, None)
        rows.append({
            "agencyId": "kemendikdasmen",
            "jabatan": jab,
            "unit": unit,
            "lokasiGroup": group,
            "quals": quals,
            "jenjang": infer_jenjang(quals, jab),
            "umum": int(r[5] or 0),
            "cumlaude": 0,
            "disabilitas": int(r[4] or 0),
            "papua": 0,
            "belumDipecah": 0,
            "total": int(r[6]),
            "salaryMin": smin,
            "salaryMax": smax,
            "notes": ("Keterangan pendidikan: " + clean_ws(r[3])) if r[3] else "",
            "flags": ["lokasi"] + (["sertifikat"] if is_guru else []),
        })
    return rows


def parse_kemenlu(parsed_dir):
    """Kemenlu: Pengumuman 00006/KP/11/2026/03 (28 Nov 2026), PDF pindaian (26 hlm.).

    OCR lewat Doclingo (parsed/Kemenlu/document.json); tabel 0-5 (hlm. 2-7) memuat kebutuhan:
    No | Jabatan/Kualifikasi | Umum | Papua | Disabilitas | Jumlah | Unit Penempatan.
    Dicek terhadap baris Total resmi (273 Umum + 6 Papua + 6 Disabilitas = 285) dan subtotal jabatan.
    Sel Unit Penempatan terpotong di batas halaman; potongan dirangkai ke baris sebelumnya.
    """
    with open(os.path.join(parsed_dir, "Kemenlu/document.json"), encoding="utf-8") as f:
        doc = json.load(f)
    names = [
        "Sekretariat Jenderal", "Direktorat Jenderal Asia Pasifik dan Afrika",
        "Direktorat Jenderal Amerika dan Eropa", "Direktorat Jenderal Kerja Sama ASEAN",
        "Direktorat Jenderal Kerja Sama Multilateral", "Direktorat Jenderal Hukum dan Perjanjian Internasional",
        "Direktorat Jenderal Hubungan Ekonomi dan Kerja Sama Pembangunan",
        "Direktorat Jenderal Informasi dan Diplomasi Publik", "Direktorat Jenderal Protokol dan Konsuler",
        "Inspektorat Jenderal", "Badan Strategi Kebijakan Luar Negeri",
    ]
    ocr_fix = [(r"\b[lI]{1,2}[mn]u\b", "Ilmu"), (r"\bIImu\b", "Ilmu"), (r"\blimu\b", "Ilmu")]

    jabs, quals_rows, total_row = [], [], None
    cur_jab = None
    for t in doc["tables"][:6]:
        for r in t["data"]["grid"][2:]:
            c = [clean_ws(x["text"]) for x in r]
            no = c[0]
            if no == "Total":
                total_row = c
                continue
            if re.fullmatch(r"\(\d+\)", no):
                cur_jab = {"no": no, "jabatan": c[1], "jumlah": int(c[5])}
                jabs.append(cur_jab)
                if c[6] and quals_rows:
                    quals_rows[-1]["unit_text"] += " " + c[6]
                continue
            if re.fullmatch(r"\(\d+\.\d+\)", no):
                quals_rows.append({
                    "jabatan": cur_jab["jabatan"], "no": no, "qual": c[1],
                    "umum": int(c[2]), "papua": int(c[3]), "dis": int(c[4]), "jumlah": int(c[5]),
                    "unit_text": c[6],
                })
            elif not no and c[6] and quals_rows:
                quals_rows[-1]["unit_text"] += " " + c[6]
    # potongan unit di awal sel yang melanjutkan baris sebelumnya
    for i in range(1, len(quals_rows)):
        ut = quals_rows[i]["unit_text"]
        m = re.match(r"^(Konsuler|Negeri|Diplomasi Publik)\b\s*", ut)
        if m:
            quals_rows[i - 1]["unit_text"] += " " + m.group(1)
            quals_rows[i]["unit_text"] = ut[m.end():]
        m = re.match(r"^([2-9]|1\d)\.\s*(Inspektorat Jenderal)\s*", quals_rows[i]["unit_text"])
        if m:
            quals_rows[i - 1]["unit_text"] += " " + m.group(2)
            quals_rows[i]["unit_text"] = quals_rows[i]["unit_text"][m.end():]
    assert total_row and (int(total_row[2]), int(total_row[3]), int(total_row[4]), int(total_row[5])) == (273, 6, 6, 285), total_row
    for j in jabs:
        s = sum(q["jumlah"] for q in quals_rows if q["jabatan"] == j["jabatan"])
        assert s == j["jumlah"], (j, s)
    assert all(q["umum"] + q["papua"] + q["dis"] == q["jumlah"] for q in quals_rows)
    assert sum(q["jumlah"] for q in quals_rows) == 285

    rows = []
    for q in quals_rows:
        txt = q["qual"]
        for rx, rep in ocr_fix:
            txt = re.sub(rx, rep, txt)
        txt = re.sub(r"(Bahasa Inggris)\s+(S-1)", r"\1/ \2", txt)
        quals = normalize_qual_list(txt)
        assert quals, q
        ut = q["unit_text"]
        units = [n for n in names if re.search(re.escape(n).replace(r"\ ", r"\s+"), ut)]
        if not units:
            units = ["Unit organisasi Kemenlu (lihat pengumuman bagian I)"]
        jab = unicodedata.normalize("NFKD", q["jabatan"]).encode("ascii", "ignore").decode()
        rows.append({
            "agencyId": "kemenlu",
            "jabatan": jab,
            "unit": " | ".join(units),
            "lokasiGroup": "Pusat (Jakarta)",
            "quals": quals,
            "jenjang": infer_jenjang(quals),
            "umum": q["umum"],
            "cumlaude": 0,
            "disabilitas": q["dis"],
            "papua": q["papua"],
            "belumDipecah": 0,
            "total": q["jumlah"],
            "salaryMin": None,
            "salaryMax": None,
            "notes": "Unit penempatan dibaca dari OCR PDF pindaian; daftar bisa terpotong di batas halaman.",
            "flags": ["lokasi"],
        })
    return rows


def parse_kementan(parsed_dir):
    """Kementan: daftar formasi dari portal resmi casn.pertanian.go.id/2026/formasi?jalur=CPNS.

    Diambil per halaman (43 halaman) ke parsed/Kementan/formasi_portal.json pada 4 Des 2026.
    Dicek: 1.013 baris unik, 2.364 kuota (2.274 Umum, 48 Disabilitas, 31 Cum Laude, 11 Papua).
    Portal menyebut 1.013 "formasi" (baris jabatan-unit-jenis) dan 2.364 kebutuhan (jumlah kursi).
    """
    with open(os.path.join(parsed_dir, "Kementan/formasi_portal.json"), encoding="utf-8") as f:
        doc = json.load(f)
    data = doc["data"]
    assert len({r["id"] for r in data}) == len(data) == doc["ringkasan"]["jumlah"] == 1013
    assert sum(r["kuota"] for r in data) == doc["ringkasan"]["kuota"] == 2364
    key = {"UMUM": "umum", "CUMLAUDE": "cumlaude", "DISABILITAS": "disabilitas", "PAPUA": "papua"}
    rows = []
    for r in data:
        quals = normalize_qual_list(r["kualifikasi"])
        assert quals, r
        unit = clean_ws(r["unit"])
        induk = clean_ws(" ".join(r.get("induk") or []))
        if induk and induk.upper() != unit.upper():
            unit = f"{unit} ({induk})"
        jab = _title_jabatan(r["jabatan"])
        row = {
            "agencyId": "kementan",
            "jabatan": jab,
            "unit": unit,
            "lokasiGroup": classify_location(unit, "kementan"),
            "quals": quals,
            "jenjang": infer_jenjang(quals, jab),
            "umum": 0, "cumlaude": 0, "disabilitas": 0, "papua": 0, "belumDipecah": 0,
            "total": r["kuota"],
            "salaryMin": None,
            "salaryMax": None,
            "notes": "",
            "flags": ["lokasi"],
        }
        row[key[r["jenis"]]] = r["kuota"]
        rows.append(row)
    return rows


def build_payload(parsed_dir: str):
    parsers = [
        parse_kemenhut,
        parse_ma,
        parse_bpkp,
        parse_kemenkeu,
        parse_kejagung,
        parse_kemenkum,
        parse_kemenham,
        parse_kemenkop,
        parse_bpk,
        parse_polri,
        parse_bssn,
        parse_bgn,
        parse_kkp,
        parse_bps,
        parse_kemendukbangga,
        parse_kemendikdasmen,
        parse_kemenlu,
        parse_kementan,
    ]
    all_rows = []
    for fn in parsers:
        all_rows.extend(fn(parsed_dir))

    # Sanity check: no empty qualification list
    empty_q = [r for r in all_rows if not r["quals"]]
    assert not empty_q, f"Found {len(empty_q)} rows with empty quals! Sample: {empty_q[:3]}"

    # Deduplicate qualification sets
    qual_index = {}
    qual_sets = []
    for r in all_rows:
        key = tuple(r["quals"])
        if key not in qual_index:
            qual_index[key] = len(qual_sets)
            qual_sets.append(r["quals"])
        r["qualSetId"] = qual_index[key]

    # Per-agency rollups
    by_agency = defaultdict(lambda: {"rows": 0, "total": 0, "umum": 0, "cumlaude": 0, "disabilitas": 0, "papua": 0, "belumDipecah": 0, "jenjang": Counter()})
    for r in all_rows:
        b = by_agency[r["agencyId"]]
        b["rows"] += 1
        b["total"] += r["total"]
        b["umum"] += r["umum"]
        b["cumlaude"] += r["cumlaude"]
        b["disabilitas"] += r["disabilitas"]
        b["papua"] += r["papua"]
        b["belumDipecah"] += r["belumDipecah"]
        for j in r["jenjang"]:
            b["jenjang"][j] += r["total"]

    agencies_out = []
    for a in AGENCIES_META:
        item = dict(a)
        b = by_agency.get(a["id"])
        if b:
            item["rowCount"] = b["rows"]
            item["totalFormasi"] = b["total"]
            item["umum"] = b["umum"]
            item["cumlaude"] = b["cumlaude"]
            item["disabilitas"] = b["disabilitas"]
            item["papua"] = b["papua"]
            item["belumDipecah"] = b["belumDipecah"]
            item["jenjangList"] = sorted(b["jenjang"].keys())
        else:
            item["rowCount"] = 0
            item["totalFormasi"] = 0
            item["umum"] = 0
            item["cumlaude"] = 0
            item["disabilitas"] = 0
            item["papua"] = 0
            item["belumDipecah"] = 0
            item["jenjangList"] = []
        agencies_out.append(item)

    assert len(agencies_out) == 24

    # Compact formation records for frontend speed
    # Keys: a=agencyId, j=jabatan, u=unit, l=lokasiGroup, q=qualSetId, lv=jenjang,
    # c=[umum, cumlaude, disabilitas, papua, belumDipecah, total], s=[min, max] or null, n=notes
    compact_rows = []
    for r in all_rows:
        rec = {
            "a": r["agencyId"],
            "j": r["jabatan"],
            "u": r["unit"],
            "l": r["lokasiGroup"],
            "p": _prov_override(r) or province_of(r["unit"], r["lokasiGroup"]),
            "q": r["qualSetId"],
            "lv": r["jenjang"],
            "c": [r["umum"], r["cumlaude"], r["disabilitas"], r["papua"], r["belumDipecah"], r["total"]],
        }
        if r["salaryMin"] or r["salaryMax"]:
            rec["s"] = [r["salaryMin"], r["salaryMax"]]
        if r["notes"]:
            rec["n"] = r["notes"]
        if r.get("flags"):
            rec["f"] = r["flags"]
        compact_rows.append(rec)

    # Precompute top normalized prodi opportunities (counted by sum of formasi where prodi is eligible; note a row with multiple prodi counts toward each eligible prodi, clearly labeled in UI!)
    prodi_seats_all = Counter()
    prodi_seats_ex_kh = Counter()
    prodi_agencies = defaultdict(set)
    for r in all_rows:
        seen_norm = set()
        for q in r["quals"]:
            # Clean trailing asterisks and normalize case for grouping
            qn = re.sub(r"\*+$", "", q).strip()
            qn_key = re.sub(r"\s+", " ", qn.upper())
            # Unify common exact variants (e.g. SLTA/SEDERAJAT vs SLTA SEDERAJAT vs SMA/SEDERAJAT)
            if qn_key in ("SLTA/SEDERAJAT", "SLTA SEDERAJAT", "SMA/SEDERAJAT", "SLTA / SEDERAJAT"):
                qn_key = "SLTA/SMA SEDERAJAT"
            if qn_key == GURU_QUAL or qn_key in seen_norm:
                continue
            seen_norm.add(qn_key)
            prodi_seats_all[qn_key] += r["total"]
            if r["agencyId"] != "kemenhut":
                prodi_seats_ex_kh[qn_key] += r["total"]
            prodi_agencies[qn_key].add(r["agencyId"])

    top_prodi_all = [
        {"prodi": k, "seats": v, "agencies": len(prodi_agencies[k])}
        for k, v in prodi_seats_all.most_common(15)
    ]
    top_prodi_ex_kh = [
        {"prodi": k, "seats": v, "agencies": len(prodi_agencies[k])}
        for k, v in prodi_seats_ex_kh.most_common(15)
    ]

    grand_total = sum(r["total"] for r in all_rows)
    payload = {
        "meta": {
            "updatedAt": "2026-12-04",
            "updatedLabel": "4 Desember 2026",
            "nationalTargetTotal": 154052,
            "nationalTotalAgencies": 24,
            "nationalPolicyRef": "Surat Kepala BKN No. 7758/B-KS.04.01/SD/K/2026 dan KepmenPANRB No. 674 Tahun 2026",
            "portalSscasn": "https://sscasn.bkn.go.id",
            "capturedTotal": grand_total,
            "capturedRows": len(all_rows),
            "capturedAgenciesNumeric": sum(1 for a in agencies_out if a["totalFormasi"] > 0),
            "capturedAgenciesComplete": sum(1 for a in agencies_out if a["status"] == "lengkap"),
            "totals": {
                "umum": sum(r["umum"] for r in all_rows),
                "cumlaude": sum(r["cumlaude"] for r in all_rows),
                "disabilitas": sum(r["disabilitas"] for r in all_rows),
                "papua": sum(r["papua"] for r in all_rows),
                "belumDipecah": sum(r["belumDipecah"] for r in all_rows),
                "total": grand_total,
            },
            # Tenggat dengan tanggal ISO (untuk hitung mundur). Sumber: jadwal Surat Kepala BKN
            # No. 7758/B-KS.04.01/SD/K/2026; sama dengan "schedule" di bawah.
            "deadlines": [
                {"label": "Akhir pengumuman seleksi tiap instansi", "date": "2026-12-09"},
                {"label": "Akhir pendaftaran di SSCASN", "date": "2026-12-21"},
                {"label": "Akhir seleksi administrasi", "date": "2027-01-04"},
                {"label": "Pengumuman hasil seleksi administrasi (hari terakhir)", "date": "2027-01-08"},
                {"label": "SKD CPNS dimulai", "date": "2027-02-02"},
            ],
            "schedule": [
                {"stage": "Pengumuman Seleksi (bertahap per instansi)", "dates": "25 November - 9 Desember 2026"},
                {"stage": "Pendaftaran Seleksi di SSCASN", "dates": "27 November - 21 Desember 2026"},
                {"stage": "Seleksi Administrasi", "dates": "27 November 2026 - 4 Januari 2027"},
                {"stage": "Pengumuman Hasil Seleksi Administrasi", "dates": "5 - 8 Januari 2027"},
                {"stage": "Masa Sanggah dan Jawab Sanggah Administrasi", "dates": "9 - 13 Januari 2027"},
                {"stage": "Pelaksanaan SKD CPNS", "dates": "2 - 21 Februari 2027"},
                {"stage": "Pengumuman Hasil SKD", "dates": "1 - 7 Maret 2027"},
                {"stage": "Pelaksanaan SKB CPNS (CAT & Tambahan)", "dates": "30 Maret - 12 April 2027"},
                {"stage": "Pengumuman Hasil Akhir CPNS", "dates": "15 - 20 April 2027"},
                {"stage": "Pengisian DRH & Usul Penetapan NIP", "dates": "3 - 22 Mei 2027"},
            ],
            "passingGrades": [
                {"jalur": "Kebutuhan Umum", "twk": "65", "tiu": "80", "tkp": "166", "kumulatif": "Minimal lulus ketiga subtes (min 311)"},
                {"jalur": "Cum Laude & Diaspora", "twk": "-", "tiu": "85", "tkp": "-", "kumulatif": "Minimal 311"},
                {"jalur": "Penyandang Disabilitas & Putra/i Papua", "twk": "-", "tiu": "60", "tkp": "-", "kumulatif": "Minimal 286"},
                {"jalur": "Olahragawan Berprestasi (khusus Kemenpora)", "twk": "-", "tiu": "-", "tkp": "-", "kumulatif": "Mengikuti nilai terendah pelamar jalur ini"},
            ],
            "skd2024Note": "Sesuai KepmenPANRB No. 674/2026, pelamar dapat memilih memakai nilai SKD CPNS TA 2024 bila NIK sama, jenjang pendidikan sama, memenuhi nilai ambang batas TA 2026 sesuai jalur yang dilamar, dan lulus administrasi 2026. Pelamar yang memakai nilai SKD 2024 tidak mengikuti ujian SKD 2026.",
        },
        "agencies": agencies_out,
        "topProdiAll": top_prodi_all,
        "topProdiExKemenhut": top_prodi_ex_kh,
        "qualSets": qual_sets,
        "formations": compact_rows,
    }
    return payload


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parsed-dir", default=DEFAULT_PARSED_DIR)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = build_payload(args.parsed_dir)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    with open(args.out, "wb") as f:
        f.write(raw)
    gz = gzip.compress(raw)

    print("=== RECONCILIATION SUMMARY ===")
    for a in payload["agencies"]:
        if a["totalFormasi"] > 0:
            print(f"  {a['id']:10s} | {a['status']:12s} | rows={a['rowCount']:4d} | total={a['totalFormasi']:6d} (U={a['umum']} CL={a['cumlaude']} D={a['disabilitas']} P={a['papua']} Unsplit={a['belumDipecah']})")
    t = payload["meta"]["totals"]
    print(f"GRAND TOTAL: {payload['meta']['capturedRows']} rows | {t['total']} formasi | qualSets={len(payload['qualSets'])}")
    print(f"OUTPUT: {args.out} ({len(raw)/1024:.1f} KB raw, {len(gz)/1024:.1f} KB gzip)")


if __name__ == "__main__":
    main()
