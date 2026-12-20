import uuid

from backend.graf import cari_siklus

TUGAS = {"nama": "bikin laporan praktikum fisika", "tenggat": "2026-12-20T23:59:00",
         "kepentingan": 3, "manfaat": 2, "durasi_menit": 120}


def buat(client, **ubah):
    r = client.post("/tasks", json={**TUGAS, **ubah})
    assert r.status_code == 201, r.text
    return r.json()


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_classify(client):
    r = client.post("/classify", json={"teks": "bayar ukt semester ini"}).json()
    assert r["kategori"] == "ADM"
    assert abs(sum(r["probabilitas"].values()) - 1) < 1e-3  # model aplikasi (regresi logistik) wajib punya probabilitas


def test_buat_dan_daftar_tugas_dengan_kategori(client):
    t = buat(client)
    assert t["kategori_prediksi"] == t["kategori_final"] == "TUL"
    assert [x["id"] for x in client.get("/tasks").json()] == [t["id"]]


def test_validasi_masukan(client):
    assert client.post("/tasks", json={**TUGAS, "kepentingan": 4}).status_code == 422
    assert client.post("/tasks", json={**TUGAS, "durasi_menit": 0}).status_code == 422
    assert client.post("/tasks", json={**TUGAS, "prasyarat_ids": [999]}).status_code == 422


def test_tanpa_atau_salah_session_id(client):
    assert client.get("/tasks", headers={"X-Session-Id": "bukan-uuid"}).status_code == 400
    del client.headers["X-Session-Id"]
    assert client.get("/tasks").status_code == 422


def test_data_antarsesi_terpisah(client):
    t = buat(client)
    lain = {"X-Session-Id": str(uuid.uuid4())}
    assert client.get("/tasks", headers=lain).json() == []
    assert client.get(f"/tasks/{t['id']}", headers=lain).status_code == 404
    # prasyarat tidak boleh menunjuk tugas sesi lain
    assert client.post("/tasks", json={**TUGAS, "prasyarat_ids": [t["id"]]}, headers=lain).status_code == 422


def test_siklus_langsung_ditolak(client):
    a = buat(client, nama="baca jurnal")
    b = buat(client, nama="tulis makalah", prasyarat_ids=[a["id"]])
    r = client.put(f"/tasks/{a['id']}", json={**TUGAS, "nama": "baca jurnal", "prasyarat_ids": [b["id"]]})
    assert r.status_code == 422 and "siklus" in r.json()["detail"]


def test_siklus_tidak_langsung_ditolak(client):
    a = buat(client, nama="a")
    b = buat(client, nama="b", prasyarat_ids=[a["id"]])
    c = buat(client, nama="c", prasyarat_ids=[b["id"]])
    r = client.put(f"/tasks/{a['id']}", json={**TUGAS, "nama": "a", "prasyarat_ids": [c["id"]]})
    assert r.status_code == 422


def test_prasyarat_diri_sendiri_ditolak(client):
    a = buat(client)
    assert client.put(f"/tasks/{a['id']}", json={**TUGAS, "prasyarat_ids": [a["id"]]}).status_code == 422


def test_ubah_prasyarat_tanpa_siklus(client):
    a, b = buat(client, nama="a"), buat(client, nama="b")
    c = buat(client, nama="c", prasyarat_ids=[a["id"]])
    r = client.put(f"/tasks/{c['id']}", json={**TUGAS, "nama": "c", "prasyarat_ids": [a["id"], b["id"]]})
    assert r.status_code == 200 and r.json()["prasyarat_ids"] == sorted([a["id"], b["id"]])


def test_hapus_membersihkan_prasyarat(client):
    a = buat(client, nama="a")
    b = buat(client, nama="b", prasyarat_ids=[a["id"]])
    assert client.delete(f"/tasks/{a['id']}").status_code == 204
    assert client.get(f"/tasks/{b['id']}").json()["prasyarat_ids"] == []
    assert client.get(f"/tasks/{a['id']}").status_code == 404


def test_koreksi_kategori_dipertahankan_saat_nama_diubah(client):
    t = buat(client)
    r = client.patch(f"/tasks/{t['id']}/kategori", json={"kategori": "PRA"}).json()
    assert r["kategori_final"] == "PRA" and r["kategori_prediksi"] == "TUL"
    r = client.put(f"/tasks/{t['id']}", json={**TUGAS, "nama": "baca bab tiga buku struktur data"}).json()
    assert r["kategori_prediksi"] == "BEL" and r["kategori_final"] == "PRA"
    assert client.patch(f"/tasks/{t['id']}/kategori", json={"kategori": "XYZ"}).status_code == 422


def test_nama_diubah_tanpa_koreksi_ikut_prediksi_baru(client):
    t = buat(client)
    r = client.put(f"/tasks/{t['id']}", json={**TUGAS, "nama": "bayar ukt semester ini"}).json()
    assert r["kategori_prediksi"] == r["kategori_final"] == "ADM"


def test_pengaturan(client):
    assert client.get("/settings").json() == {"kapasitas_harian_menit": 240}
    assert client.put("/settings", json={"kapasitas_harian_menit": 180}).status_code == 200
    assert client.get("/settings").json() == {"kapasitas_harian_menit": 180}
    assert client.put("/settings", json={"kapasitas_harian_menit": 89}).status_code == 422
    assert client.put("/settings", json={"kapasitas_harian_menit": 90}).status_code == 200
    assert client.put("/settings", json={"kapasitas_harian_menit": 1441}).status_code == 422


def test_schedule_contoh_hitung_tangan(client):
    """Skenario spesifikasi bagian 8 lewat API."""
    def t(nama, tenggat, i, b, d, pras=()):
        return buat(client, nama=nama, tenggat=f"2026-12-{tenggat}T23:59:00", kepentingan=i, manfaat=b,
                    durasi_menit=d, prasyarat_ids=list(pras))["id"]
    t1 = t("tulis laporan praktikum", 17, 3, 2, 200)
    t2 = t("baca jurnal untuk makalah", 16, 2, 3, 60)
    t3 = t("tulis makalah bab 2", 18, 2, 2, 80, [t2])
    t4 = t("bayar ukt semester ini", 15, 3, 1, 20)
    t5 = t("hubungi dosen pembimbing", 21, 1, 1, 30)
    kat = {x["id"]: x["kategori_final"] for x in client.get("/tasks").json()}
    # kategori dari model harus sama dengan contoh agar urutannya sama
    assert [kat[i] for i in (t1, t2, t3, t4, t5)] == ["TUL", "BEL", "TUL", "ADM", "KOM"]

    r = client.post("/schedule", params={"mulai": "2026-12-14"})
    assert r.status_code == 200
    j = r.json()
    urutan = [[(s["tugas_id"], s["sesi_ke"]) for b in h["blok"] for s in b["sesi"]] for h in j["hari"]]
    assert urutan == [[(t4, 1), (t2, 1), (t1, 1), (t1, 2)], [(t1, 3), (t3, 1), (t5, 1)]]
    assert [h["tanggal"] for h in j["hari"]] == ["2026-12-14", "2026-12-15"]
    assert j["kapasitas_harian_menit"] == 240 and j["peringatan"] == []


def test_schedule_memakai_kapasitas_dan_mengabaikan_tugas_selesai(client):
    client.put("/settings", json={"kapasitas_harian_menit": 90})
    a = buat(client, durasi_menit=90)
    buat(client, durasi_menit=90)
    client.put(f"/tasks/{a['id']}", json={**TUGAS, "durasi_menit": 90, "selesai": True})
    j = client.post("/schedule", params={"mulai": "2026-12-14"}).json()
    assert len(j["hari"]) == 1 and j["hari"][0]["terpakai_menit"] == 90
    assert client.post("/schedule").status_code == 200  # tanpa parameter: mulai hari ini


def test_cari_siklus_murni():
    assert cari_siklus({1: {2}, 2: {3}, 3: set()}) is None
    assert sorted(cari_siklus({1: {2}, 2: {3}, 3: {1}})) == [1, 2, 3]
    assert cari_siklus({1: {1}}) == [1]
    assert cari_siklus({}) is None


def test_endpoint_juga_tersedia_di_awalan_api(client):
    assert client.get("/api/health").json()["status"] == "ok"
    r = client.post("/api/classify", json={"teks": "bayar ukt semester ini"})
    assert r.status_code == 200 and r.json()["kategori"] == "ADM"
    assert client.get("/api/tasks").json() == client.get("/tasks").json()


def test_frontend_disajikan_tanpa_menutupi_api(tmp_path):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from backend.main import pasang_frontend

    app = FastAPI()

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    assert pasang_frontend(app, str(tmp_path)) is False  # belum ada build
    (tmp_path / "index.html").write_text("<!doctype html><title>TaskFlow AI</title>")
    assert pasang_frontend(app, str(tmp_path)) is True
    c = TestClient(app)
    assert "TaskFlow AI" in c.get("/").text
    assert c.get("/api/health").json() == {"status": "ok"}


def test_rapikan_url_mysql_railway():
    from backend.db import rapikan_url
    assert rapikan_url("mysql://u:p@h:3306/railway") == "mysql+pymysql://u:p@h:3306/railway?charset=utf8mb4"
    assert rapikan_url("mysql+pymysql://u:p@h/db?charset=utf8mb4") == "mysql+pymysql://u:p@h/db?charset=utf8mb4"
    assert rapikan_url("sqlite:///x.db") == "sqlite:///x.db"
