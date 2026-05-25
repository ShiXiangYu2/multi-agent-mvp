"""Bearer-token authentication helpers."""

from __future__ import annotations

import secrets
import os
from pathlib import Path

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.api.errors import ErrorCode, PlatformException
from src.config import Settings, get_settings

security_scheme = HTTPBearer(auto_error=False)
TOKEN_ENV_KEY = "PLATFORM_API_TOKEN"


def _resolve_env_file(settings: Settings, env_file: Path | None = None) -> Path:
    """Resolve the dotenv file path used for token persistence."""

    return env_file or settings.platform_env_file


def _read_env_value(env_file: Path, key: str) -> str | None:
    """Read a single key from a simple dotenv file."""

    if not env_file.exists():
        return None
    for line in env_file.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        name, value = stripped.split("=", 1)
        if name.strip() == key:
            return value.strip().strip('"').strip("'")
    return None


def _write_env_value(env_file: Path, key: str, value: str) -> None:
    """Create or update a key in a simple dotenv file."""

    env_file.parent.mkdir(parents=True, exist_ok=True)
    lines = env_file.read_text(encoding="utf-8").splitlines() if env_file.exists() else []
    replacement = f"{key}={value}"
    updated_lines: list[str] = []
    replaced = False
    for line in lines:
        if line.strip().startswith(f"{key}="):
            updated_lines.append(replacement)
            replaced = True
        else:
            updated_lines.append(line)
    if not replaced:
        updated_lines.append(replacement)
    env_file.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")


def is_platform_token_from_process_env() -> bool:
    """Return whether the platform token is provided by process environment."""

    return TOKEN_ENV_KEY in os.environ or "PLATFORM_PLATFORM_API_TOKEN" in os.environ


def get_or_create_platform_token(
    settings: Settings | None = None,
    env_file: Path | None = None,
) -> str:
    """Return the configured platform API token or generate and persist one."""

    resolved_settings = settings or get_settings()
    if resolved_settings.platform_api_token:
        return resolved_settings.platform_api_token

    resolved_env_file = _resolve_env_file(resolved_settings, env_file)
    persisted_token = _read_env_value(resolved_env_file, TOKEN_ENV_KEY)
    if persisted_token:
        return persisted_token

    generated_token = secrets.token_hex(16)
    _write_env_value(resolved_env_file, TOKEN_ENV_KEY, generated_token)
    get_settings.cache_clear()
    return generated_token


def rotate_platform_token(
    settings: Settings | None = None,
    env_file: Path | None = None,
) -> str:
    """Generate a new platform API token and persist it to the dotenv file."""

    resolved_settings = settings or get_settings()
    if resolved_settings.platform_api_token and is_platform_token_from_process_env():
        raise PlatformException(
            code=ErrorCode.VALIDATION_ERROR,
            message="Platform token reset is unavailable when token is set by process env",
            status_code=400,
            detail="Unset PLATFORM_API_TOKEN and use .env-managed token rotation.",
        )
    resolved_env_file = _resolve_env_file(resolved_settings, env_file)
    generated_token = secrets.token_hex(16)
    _write_env_value(resolved_env_file, TOKEN_ENV_KEY, generated_token)
    get_settings.cache_clear()
    return generated_token


async def verify_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
    settings: Settings = Depends(get_settings),
) -> str:
    """Validate the static bearer token for protected API routes."""

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise PlatformException(
            code=ErrorCode.AUTH_INVALID_TOKEN,
            message="Authorization bearer token is required",
            status_code=401,
        )
    expected_token = get_or_create_platform_token(settings)
    if not secrets.compare_digest(credentials.credentials, expected_token):
        raise PlatformException(
            code=ErrorCode.AUTH_INVALID_TOKEN,
            message="Authorization bearer token is invalid",
            status_code=401,
        )
    return credentials.credentials
