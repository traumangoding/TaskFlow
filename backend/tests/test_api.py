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
    assert abs(sum(r["probabilitas"].values()) - 1) < 1e-3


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


def test_schedule_belum_tersedia(client):
    assert client.post("/schedule").status_code == 501


def test_cari_siklus_murni():
    assert cari_siklus({1: {2}, 2: {3}, 3: set()}) is None
    assert sorted(cari_siklus({1: {2}, 2: {3}, 3: {1}})) == [1, 2, 3]
    assert cari_siklus({1: {1}}) == [1]
    assert cari_siklus({}) is None
