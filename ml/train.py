"""Pelatihan dan pemilihan model. HANYA memakai data/processed/train.csv.

Pemakaian (dari akar repositori): python -m ml.train

1. Skor validasi silang 5-lipatan berstrata dengan pengaturan bawaan (NB, SVM linear).
2. GridSearchCV 5-lipatan untuk NB, SVM linear, dan regresi logistik.
   Pilihan pra-pemrosesan (penuh: stopword+stemming Sastrawi; ringan: tanpa keduanya) dan
   fitur (TF-IDF kata 1-2 gram; atau kata + karakter 2-5 gram) ikut disetel lewat CV.
3. Model terbaik dipilih dari akurasi CV (bukan skor uji), dilatih ulang pada seluruh train.csv.
Keluaran: results/cv_bawaan.csv, results/cv_gridsearch.csv, results/model_terpilih.json,
models/kandidat_<nama>.joblib, models/taskflow_clf.joblib (model penelitian terpilih),
models/taskflow_app.joblib (model aplikasi: regresi logistik, karena punya probabilitas)
"""
import json
import os

import joblib
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_validate
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.svm import LinearSVC

from ml.preprocessing import preprocess_batch, preprocess_ringan_batch

SEED = 42
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
SKOR = {"akurasi": "accuracy", "f1_makro": "f1_macro"}


def pipeline(clf):
    return Pipeline([
        ("preprocess", FunctionTransformer(preprocess_batch)),
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
        ("clf", clf),
    ])


MODEL = {
    "naive_bayes": (MultinomialNB(), {"clf__alpha": [0.05, 0.1, 0.3, 0.5, 1.0]}),
    "svm_linear": (LinearSVC(random_state=SEED), {"clf__C": [0.1, 0.3, 1.0, 3.0, 10.0]}),
    "regresi_logistik": (LogisticRegression(max_iter=2000, random_state=SEED), {"clf__C": [1.0, 3.0, 10.0, 30.0]}),
}


def fitur_kata(sublinear):
    return TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=sublinear)


def fitur_kata_karakter(sublinear):
    return FeatureUnion([
        ("kata", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=sublinear)),
        ("karakter", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=sublinear)),
    ])


GRID_FITUR = {
    "preprocess": [FunctionTransformer(preprocess_batch), FunctionTransformer(preprocess_ringan_batch)],
    "tfidf": [fitur_kata(False), fitur_kata(True), fitur_kata_karakter(False), fitur_kata_karakter(True)],
}


def ringkas(params):
    """Ubah parameter GridSearch menjadi teks yang mudah dibaca."""
    out = {}
    for k, v in params.items():
        if k == "preprocess":
            out[k] = "ringan" if v.func is preprocess_ringan_batch else "penuh (stopword+stemming)"
        elif k == "tfidf":
            out[k] = ("kata+karakter" if isinstance(v, FeatureUnion) else "kata") + \
                (", sublinear_tf" if (v.transformer_list[0][1] if isinstance(v, FeatureUnion) else v).sublinear_tf else "")
        else:
            out[k] = v
    return out


MODEL_APLIKASI = "regresi_logistik"


def main():
    df = pd.read_csv("data/processed/train.csv", encoding="utf-8-sig")
    X, y = df["kalimat"], df["label_final"]
    os.makedirs("results", exist_ok=True)
    os.makedirs("models", exist_ok=True)
    print(f"train.csv: {len(df)} kalimat\n")

    # 1. Pengaturan bawaan
    baris = []
    for nama in ("naive_bayes", "svm_linear"):
        s = cross_validate(pipeline(MODEL[nama][0]), X, y, cv=CV, scoring=SKOR)
        baris.append({"model": nama, "akurasi_cv": s["test_akurasi"].mean(), "akurasi_sd": s["test_akurasi"].std(),
                      "f1_makro_cv": s["test_f1_makro"].mean(), "f1_makro_sd": s["test_f1_makro"].std()})
    bawaan = pd.DataFrame(baris).round(4)
    bawaan.to_csv("results/cv_bawaan.csv", index=False)
    print("CV 5-lipatan, pengaturan bawaan:\n" + bawaan.to_string(index=False) + "\n")

    # 2. GridSearchCV
    baris, terbaik = [], {}
    for nama, (clf, grid) in MODEL.items():
        gs = GridSearchCV(pipeline(clf), {**grid, **GRID_FITUR}, cv=CV, scoring=SKOR, refit="akurasi", n_jobs=1)
        gs.fit(X, y)
        i = gs.best_index_
        baris.append({"model": nama,
                      "akurasi_cv": gs.cv_results_["mean_test_akurasi"][i], "akurasi_sd": gs.cv_results_["std_test_akurasi"][i],
                      "f1_makro_cv": gs.cv_results_["mean_test_f1_makro"][i], "f1_makro_sd": gs.cv_results_["std_test_f1_makro"][i],
                      "parameter_terbaik": json.dumps(ringkas(gs.best_params_))})
        semua = pd.DataFrame(gs.cv_results_)
        semua["params"] = semua["params"].map(lambda p: json.dumps(ringkas(p)))
        semua[["params", "mean_test_akurasi", "std_test_akurasi", "mean_test_f1_makro"]].round(4) \
            .sort_values("mean_test_akurasi", ascending=False).to_csv(f"results/grid_{nama}.csv", index=False)
        terbaik[nama] = gs.best_estimator_  # refit=True: sudah dilatih ulang pada seluruh train.csv
        joblib.dump(gs.best_estimator_, f"models/kandidat_{nama}.joblib")
    hasil = pd.DataFrame(baris).round(4)
    hasil.to_csv("results/cv_gridsearch.csv", index=False)
    print("CV 5-lipatan setelah GridSearchCV:\n" + hasil.drop(columns="parameter_terbaik").to_string(index=False))
    for r in baris:
        print(f"  {r['model']}: {r['parameter_terbaik']}")

    # 3. Pilih berdasarkan akurasi CV; seri -> F1 makro
    pilih = hasil.sort_values(["akurasi_cv", "f1_makro_cv"], ascending=False).iloc[0]
    joblib.dump(terbaik[pilih.model], "models/taskflow_clf.joblib")
    info = {"model": pilih.model, "akurasi_cv": float(pilih.akurasi_cv), "f1_makro_cv": float(pilih.f1_makro_cv),
            "parameter": json.loads(pilih.parameter_terbaik),
            "alasan": "akurasi CV 5-lipatan tertinggi pada train.csv (seri -> F1 makro); data uji tidak dipakai",
            "versi": {"scikit-learn": sklearn.__version__, "pandas": pd.__version__}, "random_state": SEED}
    # Model aplikasi: regresi logistik (keputusan tim 15 Des 2026). Akurasinya praktis setara dengan
    # model terpilih, dan hanya model ini yang memberi probabilitas untuk ditampilkan di antarmuka.
    joblib.dump(terbaik[MODEL_APLIKASI], "models/taskflow_app.joblib")
    info["model_aplikasi"] = {"model": MODEL_APLIKASI, "berkas": "models/taskflow_app.joblib",
                              "alasan": "punya predict_proba untuk tingkat keyakinan di antarmuka"}
    json.dump(info, open("results/model_terpilih.json", "w"), indent=2)
    print(f"\nModel terpilih: {pilih.model} (akurasi CV {pilih.akurasi_cv:.4f}) -> models/taskflow_clf.joblib")


if __name__ == "__main__":
    main()
