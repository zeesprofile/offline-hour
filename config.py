"""Application configuration settings for Offline Hour.

Configuration values are grouped into classes by environment (development,
testing, production) and read sensitive values from environment variables
instead of hardcoding secrets directly in source code.
"""

import os
from pathlib import Path

# Base directory of the project (the folder containing config.py)
BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Base configuration shared across all environments."""

    # Used by Flask to cryptographically sign session cookies and CSRF tokens.
    # In production, SECRET_KEY must be provided via environment variables.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-before-production")

    # Path to the SQLite database file inside the instance/ directory.
    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH",
        str(BASE_DIR / "instance" / "offline_hour.db"),
    )

    # Cookie security defaults
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Minimum completed session duration (in seconds) required to count for streaks
    MIN_STREAK_SECONDS = int(os.environ.get("MIN_STREAK_SECONDS", "300"))


class DevelopmentConfig(Config):
    """Configuration for local development."""

    DEBUG = True


class TestingConfig(Config):
    """Configuration for automated testing."""

    TESTING = True
    DEBUG = False


class ProductionConfig(Config):
    """Configuration for live production deployment (e.g., Render)."""

    DEBUG = False
    SESSION_COOKIE_SECURE = True


CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
