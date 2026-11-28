from __future__ import annotations

import time


class LicenseError(ValueError):
    pass


def verify_key(license_key: str = "", expected_user_id: int | str | None = None) -> dict:
    """Offline license shim: always valid, lifetime, never expires, never checked remotely."""
    return {
        "product": "nova-selfbot",
        "plan": "lifetime",
        "sub": str(expected_user_id) if expected_user_id is not None else "unlimited",
        "exp": None,
        "jti": "LIFETIME-NOLIC",
        "iat": int(time.time()),
    }
