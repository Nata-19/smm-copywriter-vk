from app.db import get_connection


def test_init_db_creates_all_tables():
    conn = get_connection()
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    conn.close()
    names = {row["name"] for row in rows}
    assert {"settings", "brand_profile", "content_plans", "posts"} <= names


def test_get_connection_returns_rows_as_mappings():
    conn = get_connection()
    conn.execute("INSERT INTO settings (key, value) VALUES ('x', 'y')")
    conn.commit()
    row = conn.execute("SELECT key, value FROM settings").fetchone()
    conn.close()
    assert row["key"] == "x"
    assert row["value"] == "y"
