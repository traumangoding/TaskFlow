"""Membuat lembar pelabelan acak tanpa kategori. Jalankan dari akar repositori."""
import csv, random, os
SRC = "data/raw/todo_list_mahasiswa_final.md"
kategori, rows = None, []
for baris in open(SRC, encoding="utf-8"):
    if baris.startswith("## "):
        kategori = baris[3:].strip()
    elif baris.startswith("- ") and kategori:
        rows.append((baris[2:].strip(), kategori))
random.seed(42)
random.shuffle(rows)
os.makedirs("data/interim", exist_ok=True)
with open("data/interim/kunci_sementara.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id", "kalimat", "kategori_asal"])
    for i, (k, c) in enumerate(rows, 1): w.writerow([f"t{i:04d}", k, c])
for nama in ["tasks_unlabeled.csv", "lembar_pelabel1.csv", "lembar_pelabel2.csv"]:
    with open(f"data/interim/{nama}", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "kalimat"] if nama == "tasks_unlabeled.csv" else ["id", "kalimat", "label", "catatan"])
        for i, (k, c) in enumerate(rows, 1):
            w.writerow([f"t{i:04d}", k] if nama == "tasks_unlabeled.csv" else [f"t{i:04d}", k, "", ""])
print("selesai:", len(rows), "kalimat")
