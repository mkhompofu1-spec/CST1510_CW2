"""User registration, authentication, account updates and recovery."""

import re
import sqlite3
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt

RECOVERY_MAX_ATTEMPTS = 3
RECOVERY_LOCK_MINUTES = 30


def validate_username(username):
    """Allow 4-20 letters, numbers or underscores."""
    username = (username or "").strip()
    if not 4 <= len(username) <= 20:
        return False, "Username must be between 4 and 20 characters."
    if not re.fullmatch(r"[A-Za-z0-9_]+", username):
        return False, "Username can only contain letters, numbers and underscores."
    return True, "Username is valid."


def validate_password(password):
    """Apply a simple password policy suitable for this coursework app."""
    if not isinstance(password, str) or len(password) < 8:
        return False, "Password must contain at least 8 characters."
    if len(password.encode("utf-8")) > 72:
        return False, "Password must be no longer than 72 UTF-8 bytes."
    if password != password.strip():
        return False, "Password cannot start or end with a space."
    checks = [
        (r"[A-Z]", "an uppercase letter"),
        (r"[a-z]", "a lowercase letter"),
        (r"\d", "a number"),
        (r"[^A-Za-z0-9\s]", "a special character"),
    ]
    for pattern, description in checks:
        if not re.search(pattern, password):
            return False, f"Password must contain at least {description}."
    return True, "Password is valid."


def generate_hash(password):
    """Return a bcrypt password hash as text."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def is_valid_hash(password, hashed):
    """Safely check a password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, TypeError, AttributeError):
        return False


def generate_recovery_code():
    """Create a one-time recovery code. Display it once and ask the user to save it."""
    return secrets.token_urlsafe(12)


def add_user(conn, username, password_hash, role="user", recovery_hash=None):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, role, recovery_hash) VALUES (?, ?, ?, ?)",
        (username, password_hash, role, recovery_hash),
    )
    conn.commit()


def get_user(conn, username):
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()


def get_all_users(conn):
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()


def register_user(conn, username, password, recovery_code=None):
    """Register an account. Returns (success, message)."""
    username = (username or "").strip()
    valid, message = validate_username(username)
    if not valid:
        return False, message
    valid, message = validate_password(password)
    if not valid:
        return False, message
    recovery_hash = generate_hash(recovery_code) if recovery_code else None
    try:
        add_user(conn, username, generate_hash(password), recovery_hash=recovery_hash)
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Account created successfully."


def login_user(conn, username, password):
    """Check credentials without revealing whether the username exists."""
    user = get_user(conn, (username or "").strip())
    if user is not None and is_valid_hash(password or "", user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."


def update_account(conn, current_username, current_password, new_username=None, new_password=None):
    """Update the logged-in user's username and/or password after verifying current password."""
    user = get_user(conn, current_username)
    if user is None or not is_valid_hash(current_password or "", user[2]):
        return False, "Your current password is incorrect."

    target_username = (new_username or current_username).strip()
    valid, message = validate_username(target_username)
    if not valid:
        return False, message

    if new_password:
        valid, message = validate_password(new_password)
        if not valid:
            return False, message

    try:
        cur = conn.cursor()
        if new_password:
            cur.execute(
                "UPDATE users SET username = ?, password_hash = ? WHERE id = ?",
                (target_username, generate_hash(new_password), user[0]),
            )
        else:
            cur.execute("UPDATE users SET username = ? WHERE id = ?", (target_username, user[0]))
        conn.commit()
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, target_username


def create_recovery_code_for_user(conn, username, current_password):
    """Rotate a signed-in user's recovery code after verifying their password."""
    user = get_user(conn, username)
    if user is None or not is_valid_hash(current_password or "", user[2]):
        return False, "Your current password is incorrect.", None
    code = generate_recovery_code()
    conn.execute(
        "UPDATE users SET recovery_hash = ?, recovery_attempts = 0, recovery_locked_until = NULL WHERE id = ?",
        (generate_hash(code), user[0]),
    )
    conn.commit()
    return True, "Your recovery code has been renewed. Save it somewhere safe.", code


def reset_password_with_recovery(conn, username, recovery_code, new_password):
    """Reset a password using its recovery code; lock recovery after three failures."""
    user = get_user(conn, (username or "").strip())
    generic_failure = "Recovery could not be completed. Check your details or contact the administrator."
    if user is None or not user[4]:
        return False, generic_failure, None

    now = datetime.now(timezone.utc)
    locked_until = datetime.fromisoformat(user[6]) if user[6] else None
    if locked_until and now < locked_until:
        remaining = max(1, int((locked_until - now).total_seconds() // 60) + 1)
        return False, f"Recovery is temporarily locked. Try again in about {remaining} minute(s).", None

    if locked_until and now >= locked_until:
        conn.execute(
            "UPDATE users SET recovery_attempts = 0, recovery_locked_until = NULL WHERE id = ?",
            (user[0],),
        )
        conn.commit()
        user = get_user(conn, username.strip())

    if not is_valid_hash(recovery_code or "", user[4]):
        attempts = user[5] + 1
        lock_value = None
        if attempts >= RECOVERY_MAX_ATTEMPTS:
            attempts = RECOVERY_MAX_ATTEMPTS
            lock_value = (now + timedelta(minutes=RECOVERY_LOCK_MINUTES)).isoformat()
        conn.execute(
            "UPDATE users SET recovery_attempts = ?, recovery_locked_until = ? WHERE id = ?",
            (attempts, lock_value, user[0]),
        )
        conn.commit()
        if lock_value:
            return False, "Three unsuccessful recovery attempts. Password recovery is locked for 30 minutes.", None
        return False, f"{generic_failure} {RECOVERY_MAX_ATTEMPTS - attempts} attempt(s) remaining.", None

    valid, message = validate_password(new_password)
    if not valid:
        return False, message, None

    new_code = generate_recovery_code()
    conn.execute(
        "UPDATE users SET password_hash = ?, recovery_hash = ?, recovery_attempts = 0, recovery_locked_until = NULL WHERE id = ?",
        (generate_hash(new_password), generate_hash(new_code), user[0]),
    )
    conn.commit()
    return True, "Password reset successfully. Save your new recovery code.", new_code


def migrate_users_file(conn, path):
    """Import legacy users.txt records, skipping malformed or duplicate lines."""
    if not path.exists():
        return 0
    added = 0
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            try:
                name, password_hash = line.strip().split(",", 1)
            except ValueError:
                continue
            if name and password_hash and get_user(conn, name) is None:
                try:
                    add_user(conn, name, password_hash)
                    added += 1
                except sqlite3.IntegrityError:
                    continue
    return added
