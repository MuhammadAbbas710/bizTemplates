"""Shared utilities for the AI Excel Product Creation Studio."""

import os
import base64
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Theme palette definitions
THEMES = {
    "sage_green": {
        "primary": "#8FA998",
        "background": "#F5F9F2",
        "accent": "#C1D9C1",
        "text": "#2E3B2F",
        "secondary_text": "#5A7A5A",
        "warning": "#E87D3B",
        "success": "#4A90E2",
        "card_bg": "#FFFFFF",
        "table_header": "#2E3B2F",
        "table_row_alt": "#F0F4F0",
    },
    "navy_blue": {
        "primary": "#0A2740",
        "background": "#E6F0FA",
        "accent": "#FFD700",
        "text": "#FFFFFF",
        "secondary_text": "#CCD6F0",
        "warning": "#FF6B6B",
        "success": "#4A90E2",
        "card_bg": "#FFFFFF",
        "table_header": "#0A2740",
        "table_row_alt": "#F5F7FA",
    },
    "rose_gold": {
        "primary": "#B76E79",
        "background": "#FFF0F5",
        "accent": "#FDD8C7",
        "text": "#2D1B20",
        "secondary_text": "#B76E79",
        "warning": "#E87D3B",
        "success": "#4A90E2",
        "card_bg": "#FFFFFF",
        "table_header": "#2D1B20",
        "table_row_alt": "#FDF2F2",
    },
    "midnight_black": {
        "primary": "#1A1A2E",
        "background": "#16213E",
        "accent": "#FD6B1A",
        "text": "#F1F1F1",
        "secondary_text": "#BFCCD7",
        "warning": "#E87D3B",
        "success": "#4A90E2",
        "card_bg": "#1A1A2E",
        "table_header": "#1A1A2E",
        "table_row_alt": "#1E2A47",
    },
}

# Default theme
DEFAULT_THEME = "sage_green"


def get_theme_color(theme: str, role: str) -> str:
    """Get a color from the theme palette by role."""
    theme = THEMES.get(theme, THEMES[DEFAULT_THEME])
    return theme.get(role, theme["text"])


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """Convert RGB tuple to hex color."""
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def format_currency(value: float) -> str:
    """Format a number as currency string."""
    return f"${value:,.2f}"


def format_percentage(value: float) -> str:
    """Format a number as percentage string."""
    return f"{value:.1f}%"


def generate_product_id() -> str:
    """Generate a unique product ID."""
    return hashlib.sha256(
        f"{datetime.now().isoformat()}_{os.getpid()}".encode()
    ).hexdigest()[:12]


def safe_filename(filename: str) -> str:
    """Sanitize filename for safe file system use."""
    import re
    # Remove or replace unsafe characters
    safe = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Limit length
    if len(safe) > 100:
        safe = safe[:100] + "..."
    return safe


def bytes_to_base64(data: bytes) -> str:
    """Convert bytes to base64 string."""
    return base64.b64encode(data).decode('utf-8')


def base64_to_bytes(data: str) -> bytes:
    """Convert base64 string to bytes."""
    return base64.b64decode(data)


def truncate_text(text: str, max_chars: int = 50) -> str:
    """Truncate text with ellipsis if too long."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars - 3] + "..."


def get_timestamp() -> str:
    """Get current timestamp string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def validate_filename(path: str) -> bool:
    """Check if a file path is valid and exists."""
    return os.path.exists(path) if os.path.isabs(path) else os.path.exists(
        os.path.join(os.getcwd(), path)
    )


def safe_temp_dir(prefix: str = "temp_") -> str:
    """Create a safe temporary directory path."""
    import tempfile
    tmp = tempfile.mkdtemp(prefix=prefix)
    return tmp


def cleanup_temp_dir(temp_dir: str) -> None:
    """Clean up a temporary directory."""
    import shutil
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir, ignore_errors=True)


def deep_copy_dict(d: Dict[str, Any]) -> Dict[str, Any]:
    """Deep copy a dictionary."""
    import copy
    return copy.deepcopy(d)


def escape_markdown(text: str) -> str:
    """Escape markdown special characters."""
    escapes = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in escapes:
        text = text.replace(char, f'\\{char}')
    return text


# Caching helpers
def memoize(key: str, ttl_seconds: int = 3600):
    """Simple memoization decorator with TTL."""
    def decorator(func):
        if not hasattr(func, '_cache'):
            func._cache = {}

        def wrapper(*args, **kwargs):
            cache_key = key
            now = datetime.now().timestamp()

            if cache_key in func._cache:
                cached_val, cached_time = func._cache[cache_key]
                if now - cached_time < ttl_seconds:
                    return cached_val

            result = func(*args, **kwargs)
            func._cache[cache_key] = (result, now)
            return result

        return wrapper
    return decorator


# Log helpers
def setup_logging(log_file: str = "app.log") -> str:
    """Set up basic logging configuration."""
    import logging
    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), log_file)
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    return log_path


def log_event(event_type: str, message: str, details: Dict = None) -> None:
    """Log an event with type and optional details."""
    import logging
    logger = logging.getLogger(__name__)
    log_msg = f"[{event_type}] {message}"
    if details:
        log_msg += f" | Details: {str(details)}"
    logger.info(log_msg)


# Version info
APP_VERSION = "1.0.0"
APP_NAME = "AI Excel Product Creation Studio"

# Export symbols for __all__
__all__ = [
    'get_theme_color', 'hex_to_rgb', 'rgb_to_hex', 'format_currency',
    'format_percentage', 'generate_product_id', 'safe_filename',
    'bytes_to_base64', 'base64_to_bytes', 'truncate_text',
    'get_timestamp', 'validate_filename', 'safe_temp_dir',
    'cleanup_temp_dir', 'deep_copy_dict', 'escape_markdown',
    'memoize', 'setup_logging',
    'log_event', 'APP_VERSION', 'APP_NAME', 'THEMES', 'DEFAULT_THEME'
]