"""Memuat model klasifikasi sekali dan menyediakan fungsi prediksi."""
import os

import joblib

MODEL_PATH = os.environ.get("MODEL_PATH", "models/taskflow_clf.joblib")
_model = None


def muat_model():
    global _model
    if _model is None:
        _model = joblib.load(MODEL_PATH)  # merujuk ml.preprocessing: jalankan dari akar repositori
    return _model


def prediksi(teks: str) -> tuple[str, dict[str, float] | None]:
    model = muat_model()
    kategori = str(model.predict([teks])[0])
    proba = None
    if hasattr(model, "predict_proba"):  # regresi logistik/NB punya; SVM linear tidak
        p = model.predict_proba([teks])[0]
        proba = {str(k): round(float(v), 4) for k, v in zip(model.classes_, p)}
    return kategori, proba
