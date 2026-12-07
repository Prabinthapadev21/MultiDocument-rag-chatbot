from auth.auth_service import authenticate_user, register_user


def test_register_then_login(db):
    ok, _ = register_user("alice", "correct-horse")
    assert ok

    ok, user, _ = authenticate_user("alice", "correct-horse")
    assert ok
    assert user["username"] == "alice"


def test_session_user_has_no_password_material(db):
    register_user("alice", "correct-horse")
    _, user, _ = authenticate_user("alice", "correct-horse")
    assert "password_hash" not in user
    assert "salt" not in user


def test_password_is_not_stored_in_plaintext(db):
    register_user("alice", "correct-horse")
    conn = db.get_connection()
    row = conn.execute("SELECT password_hash FROM users WHERE username = 'alice'").fetchone()
    conn.close()
    assert "correct-horse" not in row["password_hash"]


def test_duplicate_username_rejected(db):
    assert register_user("alice", "correct-horse")[0]
    assert not register_user("alice", "another-pass")[0]


def test_short_password_rejected(db):
    ok, _ = register_user("bob", "short")
    assert not ok


def test_empty_fields_rejected(db):
    assert not register_user("  ", "correct-horse")[0]
    assert not register_user("bob", "")[0]


def test_wrong_password_and_unknown_user_look_the_same(db):
    register_user("alice", "correct-horse")
    ok1, user1, msg1 = authenticate_user("alice", "wrong-password")
    ok2, user2, msg2 = authenticate_user("nobody", "wrong-password")
    assert not ok1 and not ok2
    assert user1 is None and user2 is None
    assert msg1 == msg2
