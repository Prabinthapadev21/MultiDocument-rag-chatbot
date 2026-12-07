"""
auth/auth_service.py
---------------------
Login / registration logic backed by SQLite. Passwords are never stored
in plaintext: we salt + hash with PBKDF2-HMAC-SHA256 (stdlib only, no
extra dependency needed).
"""

import hashlib
import hmac
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import MIN_PASSWORD_LENGTH, PBKDF2_ITERATIONS, SALT_BYTES
from database.db_utils import get_connection


def _hash_password(password: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return dk.hex()


def register_user(username: str, password: str) -> tuple[bool, str]:
    """Create a new user. Returns (success, message)."""
    username = username.strip()
    if not username or not password:
        return False, "Username र password खाली हुन मिल्दैन।"
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password कम्तिमा {MIN_PASSWORD_LENGTH} character हुनुपर्छ।"

    conn = get_connection()
    try:
        cur = conn.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cur.fetchone() is not None:
            return False, "यो username पहिले नै लिइसकिएको छ।"

        salt = os.urandom(SALT_BYTES)
        password_hash = _hash_password(password, salt)
        conn.execute(
            "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
            (username, password_hash, salt.hex()),
        )
        conn.commit()
        return True, "Account सफलतापूर्वक बन्यो। अब login गर्नुहोस्।"
    finally:
        conn.close()


def authenticate_user(username: str, password: str) -> tuple[bool, dict | None, str]:
    """Verify credentials. Returns (success, user_row_as_dict_or_None, message)."""
    conn = get_connection()
    try:
        cur = conn.execute("SELECT * FROM users WHERE username = ?", (username.strip(),))
        row = cur.fetchone()
        # Same message for unknown user and wrong password, so the login
        # form can't be used to discover which usernames exist.
        invalid = (False, None, "Username वा password मिलेन।")
        if row is None:
            return invalid

        salt = bytes.fromhex(row["salt"])
        expected_hash = _hash_password(password, salt)
        if not hmac.compare_digest(expected_hash, row["password_hash"]):
            return invalid

        user = dict(row)
        # Never keep password material in the Streamlit session.
        user.pop("password_hash", None)
        user.pop("salt", None)
        return True, user, "Login सफल भयो।"
    finally:
        conn.close()
