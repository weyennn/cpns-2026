"""Kemendukbangga/BKKBN: Lampiran I (kualifikasi), II (rincian formasi), III (penghasilan).

Doclingo sudah dijalankan (parsed/Kemendukbangga/*), tetapi sel Lokasi yang digabung di Lampiran II
terpecah dan teksnya bocor ke kolom Jabatan. Karena tabelnya berborder, garis tabel dibaca dengan
pdfplumber dan hasilnya disimpan ke parsed/Kemendukbangga/lampiran.json.

Pakai: /usr/local/bin/python3 scripts/parse_kemendukbangga.py Informasi/Kemendukbangga parsed/Kemendukbangga/lampiran.json
"""
import json, re, sys
import pdfplumber

def norm(s):
    return re.sub(r"\s+", " ", (s or "").replace("\n", " ")).strip()

def tables(path):
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            for t in p.extract_tables():
                yield p.page_number, t

def main(src, out):
    import glob
    f1 = glob.glob(f"{src}/2.*Lampiran I -*.pdf")[0]
    f2 = glob.glob(f"{src}/3.*Lampiran II*.pdf")[0]
    f3 = glob.glob(f"{src}/4.*Lampiran III*.pdf")[0]

    # Lampiran II: No | Lokasi | Jabatan | Umum | Disabilitas | CumLaude | Papua | Total
    rows, loc, no, totals = [], None, None, None
    for pg, t in tables(f2):
        for r in t:
            r = [norm(c) for c in r]
            if len(r) != 8 or not re.fullmatch(r"\d+", r[7] or ""):
                continue
            if r[0] == "Total":
                totals = tuple(int(x) for x in r[3:8])
                continue
            if r[0]: no = r[0]
            if r[1]: loc = r[1]
            umum, dis, cum, pap, tot = (int(x) for x in r[3:8])
            assert umum + dis + cum + pap == tot, (pg, r)
            rows.append({"no": no, "lokasi": loc, "jabatan": r[2], "umum": umum,
                         "disabilitas": dis, "cumlaude": cum, "papua": pap, "total": tot})

    got = tuple(sum(r[k] for r in rows) for k in ("umum", "disabilitas", "cumlaude", "papua", "total"))
    assert got == totals == (966, 21, 52, 10, 1049), (got, totals)

    # Lampiran I: No | Lokasi | Jabatan | Kualifikasi (kadang kolom ke-5 kosong)
    quals, loc1 = {}, None
    for pg, t in tables(f1):
        for r in t:
            r = [norm(c) for c in r]
            if len(r) < 4 or r[0] == "No" or not r[2] or not r[3]:
                continue
            if r[1]: loc1 = r[1]
            quals[(loc1, r[2])] = r[3]
    byjab = {}
    for (l, j), q in quals.items():
        byjab.setdefault(j, set()).add(q)
    for r in rows:
        q = quals.get((r["lokasi"], r["jabatan"]))
        r["kualifikasi"] = q or ""
        r["qualSource"] = "lampiran1" if q else ""

    # Lampiran III: No | Jabatan | Deskripsi | Penghasilan min | max
    sal = {}
    for pg, t in tables(f3):
        for r in t:
            r = [norm(c) for c in r]
            m = [re.sub(r"[^\d]", "", c) for c in r if c.startswith("Rp")]
            if len(m) == 2 and re.fullmatch(r"\d+", r[0] or ""):
                sal[r[1].upper()] = (int(m[0]), int(m[1]))
    json.dump({"rows": rows, "salary": sal}, open(out, "w"), ensure_ascii=False, indent=1)
    print(len(rows), "baris;", sum(r["total"] for r in rows), "formasi;",
          sum(1 for r in rows if not r["kualifikasi"]), "tanpa kualifikasi;", len(sal), "jabatan bergaji")

if __name__ == "__main__":
    main(*sys.argv[1:3])
