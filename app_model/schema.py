"""Database schema creation and small, backwards-compatible migrations."""


def create_user_table(conn):
    """Create the users table and add account-recovery fields to older databases."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            recovery_hash TEXT,
            recovery_attempts INTEGER NOT NULL DEFAULT 0,
            recovery_locked_until TEXT
        )
    """)
    existing = {row[1] for row in cur.execute("PRAGMA table_info(users)").fetchall()}
    migrations = {
        "recovery_hash": "ALTER TABLE users ADD COLUMN recovery_hash TEXT",
        "recovery_attempts": "ALTER TABLE users ADD COLUMN recovery_attempts INTEGER NOT NULL DEFAULT 0",
        "recovery_locked_until": "ALTER TABLE users ADD COLUMN recovery_locked_until TEXT",
    }
    for column, statement in migrations.items():
        if column not in existing:
            cur.execute(statement)
    conn.commit()
