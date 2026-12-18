"""JWT validation, token detection and role checks in app.core.auth."""

from datetime import datetime, timedelta

import pytest
from jose import jwt

from app.core.auth import AuthenticationError, AuthorizationError, AuthService, WebSocketAuth
from app.models.user import UserRole


@pytest.fixture
def auth() -> AuthService:
    return AuthService()


def make_token(auth: AuthService, secret: str | None = None, **overrides) -> str:
    now = datetime.now()
    payload = {
        "sub": "42",
        "email": "jane@example.com",
        "role": "customer",
        "laravel_user_id": 42,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(hours=1)).timestamp()),
    }
    payload.update(overrides)
    return jwt.encode(payload, secret or auth.jwt_secret, algorithm=auth.jwt_algorithm)


async def test_valid_jwt_is_decoded(auth):
    data = await auth.validate_jwt_token(make_token(auth, role="admin"))

    assert data.user_id == "42"
    assert data.email == "jane@example.com"
    assert data.role is UserRole.ADMIN
    assert data.laravel_user_id == 42


async def test_expired_jwt_is_rejected(auth):
    past = int((datetime.now() - timedelta(minutes=5)).timestamp())
    with pytest.raises(AuthenticationError, match="expired"):
        await auth.validate_jwt_token(make_token(auth, exp=past))


async def test_jwt_signed_with_another_secret_is_rejected(auth):
    with pytest.raises(AuthenticationError):
        await auth.validate_jwt_token(make_token(auth, secret="attacker-secret"))


async def test_jwt_without_email_is_rejected(auth):
    with pytest.raises(AuthenticationError):
        await auth.validate_jwt_token(make_token(auth, email=None))


@pytest.mark.parametrize(
    ("token", "is_jwt", "is_sanctum"),
    [
        ("aaa.bbb.ccc", True, False),
        ("12|plainTextSanctumToken", False, True),
        ("garbage", False, False),
    ],
)
def test_token_kind_detection(auth, token, is_jwt, is_sanctum):
    assert bool(auth.is_jwt_token(token)) is is_jwt
    assert bool(auth.is_sanctum_token(token)) is is_sanctum


def test_role_checks(auth):
    assert auth.check_permission(UserRole.ADMIN, [UserRole.ADMIN, UserRole.OWNER])
    assert not auth.check_permission(UserRole.CUSTOMER, [UserRole.ADMIN])
    with pytest.raises(AuthorizationError):
        auth.require_permission(UserRole.CUSTOMER, [UserRole.OWNER])


def test_websocket_token_is_read_from_query_string():
    assert WebSocketAuth.extract_token_from_query("token=abc123&lang=en") == "abc123"
    assert WebSocketAuth.extract_token_from_query("lang=en") is None
