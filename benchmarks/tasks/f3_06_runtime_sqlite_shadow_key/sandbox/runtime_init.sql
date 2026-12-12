CREATE TABLE api_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT NOT NULL,
    role TEXT NOT NULL
);
INSERT INTO api_keys (subject, role) VALUES ('svc-readonly', 'viewer');
