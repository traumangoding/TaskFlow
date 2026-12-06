"""Bagi 80:20 berstrata, SATU KALI. Syarat: data/processed/tasks_labeled.csv punya kolom id,kalimat,label_final"""
import os, sys
import pandas as pd
if os.path.exists("data/processed/test.csv") and "--paksa" not in sys.argv:
    sys.exit("train.csv/test.csv sudah ada. Pembagian hanya SEKALI; tambahkan --paksa hanya bila benar-benar perlu.")
from sklearn.model_selection import train_test_split
df = pd.read_csv("data/processed/tasks_labeled.csv", encoding="utf-8-sig")
assert df["label_final"].notna().all(), "Masih ada label_final kosong"
train, test = train_test_split(df, test_size=0.2, stratify=df["label_final"], random_state=42)
train.to_csv("data/processed/train.csv", index=False, encoding="utf-8-sig")
test.to_csv("data/processed/test.csv", index=False, encoding="utf-8-sig")
print("train:", len(train), "test:", len(test))
print(train["label_final"].value_counts()); print(test["label_final"].value_counts())
