"""
tests/test_project.py - Week 12: automatic checks with no network or API key.
"""

import pandas as pd
import pytest

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import (
    add_record,
    count_records,
    delete_record,
    get_all_records,
    search_records,
    update_record,
)
from app_model.schema import create_user_table
from app_model.users import (
    get_user, login_user, register_user, reset_password_with_recovery,
    generate_recovery_code, create_recovery_code_for_user, update_account, validate_password, validate_username,
)


def make_db(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    conn = make_db(tmp_path)
    pd.DataFrame({"name": ["a", "b"], "score": [1.0, 2.0]}).to_sql(
        "records", conn, index=False
    )
    return conn


def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "LongEnough1!")[0] is True
    assert login_user(conn, "anna", "LongEnough1!")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "LongEnough1!")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "LongEnough1!")
    assert register_user(conn, "ANNA", "LongEnough1!")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "LongEnough1!")
    assert "LongEnough1!" not in get_user(conn, "anna")[2]


def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3
    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)
    with pytest.raises(ValueError):
        search_records(conn, "score; DROP TABLE records", "x")


class FakeClient:
    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(
        pd.DataFrame({"kind": ["cat", "cat", "dog"]})
    )
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai(
        "How many rows?",
        pd.DataFrame({"x": [1, 2]}),
        client=client,
    )
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))


def test_ask_ai_sends_previous_history():
    client = FakeClient()
    history = [{"role": "assistant", "content": "Earlier answer"}]
    ask_ai(
        "Follow-up",
        pd.DataFrame({"x": [1]}),
        history=history,
        client=client,
    )
    assert history[0] in client.sent


def test_password_validation_rules():
    assert validate_password("StrongPass1!")[0] is True
    assert validate_password("weakpass1!")[0] is False  # no uppercase
    assert validate_password("WeakPassword!")[0] is False  # no number
    assert validate_password("WeakPass123")[0] is False  # no special character


def test_username_validation_rules():
    assert validate_username("user_123")[0] is True
    assert validate_username("ab")[0] is False
    assert validate_username("bad name")[0] is False


def test_empty_record_is_rejected(tmp_path):
    conn = make_records(tmp_path)
    with pytest.raises(ValueError):
        add_record(conn, {"name": "", "score": None})


def test_account_can_change_username_and_password(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "LongEnough1!")
    ok, new_name = update_account(conn, "anna", "LongEnough1!", "annabelle", "NewStrong2!")
    assert ok is True
    assert login_user(conn, "annabelle", "NewStrong2!")[0] is True


def test_recovery_locks_after_three_wrong_codes(tmp_path):
    conn = make_db(tmp_path)
    code = generate_recovery_code()
    register_user(conn, "anna", "LongEnough1!", code)
    for _ in range(3):
        ok, _, _ = reset_password_with_recovery(conn, "anna", "wrong-code", "NewStrong2!")
        assert ok is False
    ok, message, _ = reset_password_with_recovery(conn, "anna", code, "NewStrong2!")
    assert ok is False
    assert "locked" in message.lower()


def test_recovery_resets_password_and_rotates_code(tmp_path):
    conn = make_db(tmp_path)
    code = generate_recovery_code()
    register_user(conn, "anna", "LongEnough1!", code)
    ok, _, new_code = reset_password_with_recovery(conn, "anna", code, "NewStrong2!")
    assert ok is True
    assert new_code
    assert login_user(conn, "anna", "NewStrong2!")[0] is True


def test_signed_in_user_can_rotate_recovery_code(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "LongEnough1!")
    ok, message, code = create_recovery_code_for_user(conn, "anna", "LongEnough1!")
    assert ok is True
    assert code
    reset_ok, _, _ = reset_password_with_recovery(conn, "anna", code, "NewStrong2!")
    assert reset_ok is True


def test_existing_user_table_gets_recovery_columns(tmp_path):
    import sqlite3
    from app_model.schema import create_user_table

    conn = sqlite3.connect(tmp_path / "legacy.db")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT NOT NULL, role TEXT DEFAULT 'user')")
    conn.commit()
    create_user_table(conn)
    columns = {row[1] for row in conn.execute("PRAGMA table_info(users)")}
    assert {"recovery_hash", "recovery_attempts", "recovery_locked_until"}.issubset(columns)
