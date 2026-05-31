from app.core.rbac import Role
from app.core.security import (
    create_access_token,
    decode_token,
    hash_password,
    validate_password_strength,
    verify_password,
)


def test_password_hashing_roundtrip():
    h = hash_password("Str0ng!Passw0rd")
    assert verify_password("Str0ng!Passw0rd", h)
    assert not verify_password("Wrong", h)


def test_password_policy():
    assert validate_password_strength("Str0ng!Passw0rd")
    assert not validate_password_strength("weak")
    assert not validate_password_strength("NoNumber!")


def test_jwt_roundtrip():
    token = create_access_token("42", Role.DOCTOR.value)
    payload = decode_token(token)
    assert payload["sub"] == "42"
    assert payload["role"] == Role.DOCTOR.value
    assert payload["type"] == "access"


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_protected_requires_token(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401
