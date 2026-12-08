"""Pytest shared fixtures for offline unit and integration tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from deep_neural_network.domain.models import RawFaceDataset
from deep_neural_network.infra.datasets import (
    FaceDatasetProvider,
    export_synthetic_face_directory,
)
from deep_neural_network.interfaces.container import AppContainer, build_container


@pytest.fixture()
def synthetic_dataset_dir(tmp_path: Path) -> Path:
    """Create a deterministic 16-subject x 10-image synthetic face PNG directory."""
    out_dir = tmp_path / "synthetic_faces"
    return export_synthetic_face_directory(
        out_dir,
        num_subjects=16,
        images_per_subject=10,
        seed=42,
    )


@pytest.fixture()
def synthetic_raw_dataset(synthetic_dataset_dir: Path, tmp_path: Path) -> RawFaceDataset:
    """Load the synthetic face directory into a RawFaceDataset."""
    provider = FaceDatasetProvider(cache_dir=tmp_path / "cache")
    return provider.load("directory", data_dir=synthetic_dataset_dir)


@pytest.fixture()
def app_container(tmp_path: Path) -> AppContainer:
    """Build an isolated AppContainer backed by tmp_path storage."""
    return build_container(
        db_path=tmp_path / "experiments.sqlite3",
        artifacts_dir=tmp_path / "artifacts",
        cache_dir=tmp_path / "cache",
    )
