"""Ubah teks skenario (format pipa di scenarios/README.md) menjadi berkas JSON.

Pemakaian:
    python -m simulation.konversi_skenario                 # semua scenarios/sumber/*.txt -> scenarios/sNN.json
    python -m simulation.konversi_skenario --cek           # hanya laporkan, tidak menulis berkas

Aturan:
- Tanda * pada nilai berarti perkiraan. Tanda dibuang dari angka, lalu nama kolomnya
  dicatat di "perkiraan" (per tugas) dan "kapasitas_perkiraan" (per skenario).
- Kapasitas kosong -> 240 menit (nilai bawaan spesifikasi A3) dan dicatat "kapasitas_bawaan": true.
- Bila scenarios/tinjau_kategori.csv berisi kategori_final (keputusan tim), kategori itu dipakai;
  kategori asli penyusun disimpan di "kategori_penyusun".
- Nomor skenario diberi ulang berurutan antarpenyusun (urutan berkas: URUTAN di bawah)
  agar tidak bertabrakan; nomor asli disimpan di "id_asal".
"""
import argparse
import csv
import json
import os
import re

URUTAN = ["ATW", "KH", "S", "MEDT"]
KOLOM = ["tenggat_hari", "kepentingan", "manfaat", "durasi_menit"]
KAPASITAS_BAWAAN = 240


def _angka(teks: str, kolom: str, perkiraan: list[str]) -> int:
    t = teks.strip()
    if t.endswith("*"):
        perkiraan.append(kolom)
        t = t[:-1].strip()
    if kolom == "tenggat_hari":
        m = re.fullmatch(r"H\+?(\d+)", t, re.I)
        if not m:
            raise ValueError(f"tenggat tidak dikenali: {teks!r}")
        return int(m.group(1))
    return int(t)


def urai(teks: str, sumber: str) -> list[dict]:
    hasil, sk = [], None
    for no, baris in enumerate(teks.splitlines(), 1):
        b = baris.strip()
        if b.startswith("SKENARIO "):
            sk = {"id_asal": b.split()[1], "sumber": f"{sumber}:{no}", "tugas": []}
            hasil.append(sk)
        elif sk is None:
            continue
        elif b.startswith("Penyusun:"):
            sk["penyusun"] = b.split(":", 1)[1].strip()
        elif b.startswith("Deskripsi:"):
            sk["deskripsi"] = b.split(":", 1)[1].strip()
        elif b.startswith("Kapasitas:"):
            v = b.split(":", 1)[1].strip()
            if not v:
                sk["kapasitas_harian_menit"], sk["kapasitas_bawaan"] = KAPASITAS_BAWAAN, True
            else:
                sk["kapasitas_perkiraan"] = v.endswith("*")
                sk["kapasitas_harian_menit"] = int(v.rstrip("*").strip())
        elif "|" in b:
            f = [x.strip() for x in b.split("|")]
            if len(f) != 8:
                raise ValueError(f"{sumber}:{no}: harus 8 kolom, ada {len(f)}")
            perk: list[str] = []
            t = {"id": int(f[0]), "nama": f[1], "kategori": f[2].upper()}
            for kol, v in zip(KOLOM, f[3:7]):
                t[kol] = _angka(v, kol, perk)
            t["prasyarat"] = [] if f[7] in ("-", "") else [int(x) for x in re.split(r"\s*,\s*", f[7])]
            t["perkiraan"] = perk
            sk["tugas"].append(t)
    return hasil


def periksa_tambahan(sk: dict) -> list[str]:
    """Catatan di luar validator: prasyarat yang tenggatnya lebih lambat dari tugas yang bergantung."""
    cat = []
    per_id = {t["id"]: t for t in sk["tugas"]}
    for t in sk["tugas"]:
        for p in t["prasyarat"]:
            if p in per_id and per_id[p]["tenggat_hari"] > t["tenggat_hari"]:
                cat.append(f"tugas {t['id']} (H+{t['tenggat_hari']}) bergantung pada tugas {p} "
                           f"yang tenggatnya lebih lambat (H+{per_id[p]['tenggat_hari']})")
    return cat


def baca_keputusan(path: str) -> dict[tuple[str, int], str]:
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {(r["skenario"], int(r["tugas"])): r["kategori_final"].strip().upper()
                for r in csv.DictReader(f) if r.get("kategori_final", "").strip()}


def terapkan_keputusan(sk_id: str, tugas: list[dict], keputusan: dict) -> None:
    for t in tugas:
        baru = keputusan.get((sk_id, t["id"]))
        if baru and baru != t["kategori"]:
            t["kategori_penyusun"], t["kategori"] = t["kategori"], baru


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sumber", default="scenarios/sumber")
    ap.add_argument("--keluaran", default="scenarios")
    ap.add_argument("--tinjau", default="scenarios/tinjau_kategori.csv")
    ap.add_argument("--cek", action="store_true")
    a = ap.parse_args()

    semua = []
    for nama in URUTAN:
        p = os.path.join(a.sumber, f"{nama}.txt")
        if os.path.exists(p):
            semua += urai(open(p, encoding="utf-8").read(), f"sumber/{nama}.txt")

    keputusan = baca_keputusan(a.tinjau)
    peta = []
    for i, sk in enumerate(semua, 1):
        sk_id = f"s{i:02d}"
        terapkan_keputusan(sk_id, sk["tugas"], keputusan)
        d = {"id": sk_id, "id_asal": sk["id_asal"], "penyusun": sk["penyusun"], "deskripsi": sk["deskripsi"],
             "kapasitas_harian_menit": sk["kapasitas_harian_menit"],
             "kapasitas_perkiraan": sk.get("kapasitas_perkiraan", False),
             "kapasitas_bawaan": sk.get("kapasitas_bawaan", False),
             "sumber": sk["sumber"], "tugas": sk["tugas"]}
        peta.append((sk_id, sk["penyusun"], sk["id_asal"], len(sk["tugas"])))
        for c in periksa_tambahan(d):
            print(f"[catatan] {sk_id} ({sk['penyusun']} {sk['id_asal']}): {c}")
        if not a.cek:
            with open(os.path.join(a.keluaran, f"{sk_id}.json"), "w", encoding="utf-8") as f:
                f.write("{\n")
                kepala = {k: v for k, v in d.items() if k != "tugas"}
                for k, v in kepala.items():
                    f.write(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n")
                f.write('  "tugas": [\n')
                f.write(",\n".join("    " + json.dumps(t, ensure_ascii=False) for t in d["tugas"]))
                f.write("\n  ]\n}\n")
    print(f"{len(peta)} skenario" + ("" if a.cek else f" ditulis ke {a.keluaran}/"))
    for r in peta:
        print("  %s <- %s %s (%d tugas)" % r)


if __name__ == "__main__":
    main()
