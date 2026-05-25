"""Security helpers for sensitive platform data."""

from __future__ import annotations

import base64
import hashlib
from pathlib import Path

from cryptography.fernet import Fernet

from src.config import Settings, get_settings

ENCRYPTION_ENV_KEY = "PLATFORM_ENCRYPTION_KEY"


def _resolve_env_file(settings: Settings, env_file: Path | None = None) -> Path:
    """Resolve the dotenv file used for security key persistence."""

    return env_file or settings.platform_env_file


def _read_env_value(env_file: Path, key: str) -> str | None:
    """Read a single value from a simple dotenv file."""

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
    """Create or update a value in a simple dotenv file."""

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


def _derive_fernet_key(secret: str) -> bytes:
    """Derive a Fernet-compatible key from a configured secret."""

    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


def _normalize_fernet_key(secret: str) -> bytes:
    """Return a Fernet-compatible key for configured or generated secrets."""

    encoded = secret.encode("utf-8")
    try:
        Fernet(encoded)
    except ValueError:
        return _derive_fernet_key(secret)
    return encoded


def get_or_create_encryption_key(
    settings: Settings | None = None,
    env_file: Path | None = None,
) -> str:
    """Return the configured encryption key or generate and persist one."""

    resolved_settings = settings or get_settings()
    if resolved_settings.platform_encryption_key:
        return resolved_settings.platform_encryption_key

    resolved_env_file = _resolve_env_file(resolved_settings, env_file)
    persisted_key = _read_env_value(resolved_env_file, ENCRYPTION_ENV_KEY)
    if persisted_key:
        return persisted_key

    generated_key = Fernet.generate_key().decode("utf-8")
    _write_env_value(resolved_env_file, ENCRYPTION_ENV_KEY, generated_key)
    get_settings.cache_clear()
    return generated_key


def get_fernet(settings: Settings | None = None) -> Fernet:
    """Build a Fernet instance from platform settings."""

    secret = get_or_create_encryption_key(settings)
    return Fernet(_normalize_fernet_key(secret))


def encrypt_secret(value: str, settings: Settings | None = None) -> str:
    """Encrypt a sensitive string for database storage."""

    return get_fernet(settings).encrypt(value.encode("utf-8")).decode("utf-8")


def decrypt_secret(value: str, settings: Settings | None = None) -> str:
    """Decrypt a sensitive string from database storage."""

    return get_fernet(settings).decrypt(value.encode("utf-8")).decode("utf-8")
