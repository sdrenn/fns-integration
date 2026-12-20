PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    fio                 TEXT    NOT NULL,
    inn                 TEXT    UNIQUE,
    phone               TEXT,
    status              TEXT    NOT NULL DEFAULT 'PENDING'
                        CHECK (status IN ('PENDING','IN_PROGRESS','COMPLETED','FAILED')),
    permissions         TEXT    NOT NULL DEFAULT '[]',   -- JSON-массив
    confirmed_permissions TEXT  NOT NULL DEFAULT '[]',   -- JSON-массив
    created_at          TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at          TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_users_inn   ON users(inn);
CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone);

CREATE TABLE IF NOT EXISTS audit_log (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at          TEXT    NOT NULL DEFAULT (datetime('now')),
    direction           TEXT    NOT NULL CHECK (direction IN ('OUTGOING','INCOMING')),
    method_name         TEXT    NOT NULL,
    payload             TEXT    NOT NULL,
    related_user_id     INTEGER REFERENCES users(id) ON DELETE SET NULL,
    related_message_id  TEXT,
    http_status         INTEGER,
    soap_status         TEXT,
    error_text          TEXT
);

CREATE INDEX IF NOT EXISTS idx_audit_user    ON audit_log(related_user_id);
CREATE INDEX IF NOT EXISTS idx_audit_message ON audit_log(related_message_id);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_log(created_at);
