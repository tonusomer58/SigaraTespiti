-- ==============================================================================
-- GÖKBÖRÜ AI — PostgreSQL 16 Veritabanı Başlangıç Şeması
-- Melih Başaran — İP 3.1 & 3.2
-- ==============================================================================

-- 1. Kameralar Tablosu
CREATE TABLE IF NOT EXISTS kameralar (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    location VARCHAR(200) NOT NULL,
    rtsp_url VARCHAR(500) NOT NULL,
    stream_key VARCHAR(80) UNIQUE NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    description TEXT,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc') NOT NULL,
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc') NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_kameralar_stream_key ON kameralar(stream_key);

-- 2. İhlaller Tablosu
CREATE TABLE IF NOT EXISTS ihlaller (
    id VARCHAR(80) PRIMARY KEY,
    camera_id INTEGER REFERENCES kameralar(id) ON DELETE CASCADE NOT NULL,
    track_id INTEGER NOT NULL,
    timestamp TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc') NOT NULL,
    conf FLOAT NOT NULL,
    y_rel FLOAT NOT NULL,
    crowd_person_count INTEGER DEFAULT 1 NOT NULL,
    source VARCHAR(255),
    snapshot_url VARCHAR(500) NOT NULL,
    person_crop_url VARCHAR(500),
    clip_url VARCHAR(500),
    status VARCHAR(30) DEFAULT 'CONFIRMED' NOT NULL,
    operator_notes TEXT,
    telegram_caption TEXT,
    telegram_json_url VARCHAR(500),
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc') NOT NULL,
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc') NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ihlaller_camera_id ON ihlaller(camera_id);
CREATE INDEX IF NOT EXISTS idx_ihlaller_timestamp ON ihlaller(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_ihlaller_status ON ihlaller(status);

-- 3. Bildirim Günlükleri Tablosu
CREATE TABLE IF NOT EXISTS bildirim_loglari (
    id SERIAL PRIMARY KEY,
    violation_id VARCHAR(80) REFERENCES ihlaller(id) ON DELETE CASCADE NOT NULL,
    channel VARCHAR(30) NOT NULL,
    status VARCHAR(30) DEFAULT 'PENDING' NOT NULL,
    recipient VARCHAR(200),
    message_payload TEXT,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0 NOT NULL,
    sent_at TIMESTAMP WITHOUT TIME ZONE,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc') NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_bildirim_violation_id ON bildirim_loglari(violation_id);
CREATE INDEX IF NOT EXISTS idx_bildirim_channel ON bildirim_loglari(channel);
CREATE INDEX IF NOT EXISTS idx_bildirim_status ON bildirim_loglari(status);

-- 4. Kullanıcılar Tablosu
CREATE TABLE IF NOT EXISTS kullanicilar (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE,
    full_name VARCHAR(120) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'OPERATOR' NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    fcm_token VARCHAR(500),
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc') NOT NULL,
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc') NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_kullanicilar_username ON kullanicilar(username);

-- 5. Başlangıç Seed Verileri
INSERT INTO kullanicilar (username, email, full_name, hashed_password, role, is_active)
VALUES 
    ('admin', 'admin@gokboru.local', 'GÖKBÖRÜ Sistem Yöneticisi', 'pbkdf2_sha256$admin123', 'ADMIN', TRUE),
    ('operator', 'operator@gokboru.local', 'Güvenlik Operatörü Melih', 'pbkdf2_sha256$operator123', 'OPERATOR', TRUE)
ON CONFLICT (username) DO NOTHING;

INSERT INTO kameralar (name, location, rtsp_url, stream_key, is_active, description)
VALUES 
    ('Ana Turnike Giriş Kamerası', 'A Blok Zemin Kat', 'rtsp://mediamtx:8554/cam1', 'cam1', TRUE, 'Turnike girişini denetleyen 1080p RTSP akışı'),
    ('Yangın Merdiveni ve Koridor', 'B Blok 2. Kat', 'rtsp://mediamtx:8554/cam2', 'cam2', TRUE, 'Yüksek yangın riski taşıyan kapalı koridor')
ON CONFLICT (stream_key) DO NOTHING;
