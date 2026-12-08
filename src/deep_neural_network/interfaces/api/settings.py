"""Environment-configurable settings for the FastAPI read-only & inference server."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

DEFAULT_CORS_ORIGINS: tuple[str, ...] = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
)
DEFAULT_MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


@dataclass(frozen=True, slots=True)
class ApiSettings:
    """Immutable configuration for storage paths, CORS allowlist, and upload safety limits."""

    db_path: Path = Path("data/experiments.sqlite3")
    artifacts_dir: Path = Path("data/artifacts")
    cache_dir: Path = Path("data/cache")
    samples_dir: Path = Path("data/samples/offline_faces")
    cors_origins: tuple[str, ...] = DEFAULT_CORS_ORIGINS
    max_upload_bytes: int = DEFAULT_MAX_UPLOAD_BYTES

    @classmethod
    def from_env(cls) -> ApiSettings:
        raw_origins = os.environ.get("DNN_CORS_ORIGINS", "").strip()
        origins = (
            tuple(item.strip() for item in raw_origins.split(",") if item.strip())
            if raw_origins
            else DEFAULT_CORS_ORIGINS
        )
        raw_max_bytes = os.environ.get("DNN_MAX_UPLOAD_BYTES", "").strip()
        max_bytes = int(raw_max_bytes) if raw_max_bytes else DEFAULT_MAX_UPLOAD_BYTES
        return cls(
            db_path=Path(os.environ.get("DNN_DB_PATH", "data/experiments.sqlite3")),
            artifacts_dir=Path(os.environ.get("DNN_ARTIFACTS_DIR", "data/artifacts")),
            cache_dir=Path(os.environ.get("DNN_CACHE_DIR", "data/cache")),
            samples_dir=Path(os.environ.get("DNN_SAMPLES_DIR", "data/samples/offline_faces")),
            cors_origins=origins,
            max_upload_bytes=max(1024, max_bytes),
        )
