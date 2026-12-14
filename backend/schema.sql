-- Skema MySQL TaskFlow AI (MySQL 8 / MariaDB 10.6+).
-- Pakai: mysql -u root -p < backend/schema.sql
-- Jadwal tidak disimpan; ia dihitung ulang dari tugas setiap kali diminta.
-- session_id: UUID anonim dari peramban, agar data tiap penguji tidak bercampur (tanpa autentikasi).

CREATE DATABASE IF NOT EXISTS taskflow CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE taskflow;

CREATE TABLE IF NOT EXISTS tugas (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    session_id        VARCHAR(36)  NOT NULL,
    nama              VARCHAR(255) NOT NULL,
    kategori_prediksi ENUM('BEL','TUL','PRA','KOM','ADM') NOT NULL,
    kategori_final    ENUM('BEL','TUL','PRA','KOM','ADM') NOT NULL,
    tenggat           DATETIME     NOT NULL,
    kepentingan       TINYINT      NOT NULL CHECK (kepentingan BETWEEN 1 AND 3),
    manfaat           TINYINT      NOT NULL CHECK (manfaat BETWEEN 1 AND 3),
    durasi_menit      INT          NOT NULL CHECK (durasi_menit > 0),
    selesai           BOOLEAN      NOT NULL DEFAULT FALSE,
    dibuat            DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tugas_session (session_id)
) ENGINE=InnoDB;

-- (tugas_id, prasyarat_id): tugas_id baru boleh dikerjakan setelah prasyarat_id selesai.
CREATE TABLE IF NOT EXISTS prasyarat (
    tugas_id     INT NOT NULL,
    prasyarat_id INT NOT NULL,
    PRIMARY KEY (tugas_id, prasyarat_id),
    CONSTRAINT fk_prasyarat_tugas FOREIGN KEY (tugas_id)     REFERENCES tugas(id) ON DELETE CASCADE,
    CONSTRAINT fk_prasyarat_pra   FOREIGN KEY (prasyarat_id) REFERENCES tugas(id) ON DELETE CASCADE,
    CONSTRAINT ck_prasyarat_diri  CHECK (tugas_id <> prasyarat_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS koreksi_kategori (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    tugas_id          INT NOT NULL,
    kategori_prediksi ENUM('BEL','TUL','PRA','KOM','ADM') NOT NULL,
    kategori_koreksi  ENUM('BEL','TUL','PRA','KOM','ADM') NOT NULL,
    waktu             DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_koreksi_tugas FOREIGN KEY (tugas_id) REFERENCES tugas(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pengaturan (
    session_id             VARCHAR(36) PRIMARY KEY,
    kapasitas_harian_menit INT NOT NULL DEFAULT 240,
    -- Minimal 90 menit (= satu blok fokus maksimal), lihat docs/spesifikasi_penjadwal.md
    CONSTRAINT ck_kapasitas CHECK (kapasitas_harian_menit BETWEEN 90 AND 1440)
) ENGINE=InnoDB;

-- Migrasi basis data yang dibuat dengan versi lama skema ini (batas bawah 30 menit):
--   UPDATE pengaturan SET kapasitas_harian_menit = 90 WHERE kapasitas_harian_menit < 90;
--   ALTER TABLE pengaturan DROP CONSTRAINT <nama_lama>;   -- lihat SHOW CREATE TABLE pengaturan
--   ALTER TABLE pengaturan ADD CONSTRAINT ck_kapasitas CHECK (kapasitas_harian_menit BETWEEN 90 AND 1440);
