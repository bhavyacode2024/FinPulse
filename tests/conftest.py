import os
import pytest

# Ensure OpenMP runtimes (libomp in LightGBM, torch, and FAISS) do not deadlock or collide on macOS
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import lightgbm as _lgb  # noqa: F401, E402 — load LightGBM dylib before torch/faiss on macOS
from app.config import get_settings


@pytest.fixture
def isolated_storage(tmp_path, monkeypatch):
    """Point SQLite + raw uploads at a temp dir so tests never touch real data."""
    monkeypatch.setenv("FINPULSE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("FINPULSE_DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
