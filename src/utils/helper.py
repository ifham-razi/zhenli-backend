"""Miscellaneous helper utilities."""

import base64
import os


def image_to_base64(image_path: str) -> str:
    """Convert an image file to a base64-encoded string.
    
    Returns an empty string if the file does not exist.
    """
    if not os.path.exists(image_path):
        return ""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")
