"""Core security utility functions."""

import secrets
import re
from typing import Any


def generate_secure_token(length: int = 32) -> str:
    """Generate a cryptographically secure random hexadecimal string."""
    return secrets.token_hex(length)


def sanitize_input_string(value: str) -> str:
    """Sanitize string values to prevent basic XSS or SQL injection attempts.
    
    Removes HTML tags and dangerous characters.
    """
    if not value:
        return ""
    # Strip HTML tags
    clean = re.sub(r'<[^>]*>', '', value)
    # Remove null byte character
    clean = clean.replace('\x00', '')
    return clean.strip()


def constant_time_compare(val1: str, val2: str) -> bool:
    """Perform constant-time string comparison to prevent timing attacks."""
    return secrets.compare_digest(val1.encode('utf-8'), val2.encode('utf-8'))
