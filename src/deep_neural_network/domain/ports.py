"""Abstract Protocol ports inverting dependencies between application and infra."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.models import (
    DatasetSource,
    ExperimentRunRecord,
    RawFaceDataset,
    TaskSpec,
    TrainingConfig,
    TrainingOutput,
)


class DatasetProvider(Protocol):
    """Loads standard Olivetti or offline local directory face datasets."""

    def load(
        self,
        source: DatasetSource,
        *,
        data_dir: Path | None = None,
        npz_path: Path | None = None,
    ) -> RawFaceDataset: ...


class ImageCodec(Protocol):
    """Decodes raw image bytes to 64x64 grayscale [0,1] arrays and encodes PNG previews."""

    def decode_face_64x64(self, raw_bytes: bytes) -> NDArray[np.float32]: ...

    def encode_preview_png_base64(self, face_64x64: NDArray[np.float32]) -> str: ...


class ClassifierEngine(Protocol):
    """Unified training, probability prediction, and safe weight persistence contract."""

    @property
    def engine_name(self) -> str: ...

    @property
    def weights_filename(self) -> str: ...

    def fit(
        self,
        x_train: NDArray[np.float64],
        y_train: NDArray[np.int64],
        x_eval: NDArray[np.float64],
        y_eval: NDArray[np.int64],
        num_classes: int,
        config: TrainingConfig,
    ) -> TrainingOutput: ...

    def predict_proba(self, x: NDArray[np.float64]) -> NDArray[np.float64]: ...

    def save_weights(self, path: Path) -> None: ...

    def load_weights(
        self,
        path: Path,
        *,
        input_dim: int,
        num_classes: int,
        config: TrainingConfig,
    ) -> None: ...


class TaskEngineRegistry(Protocol):
    """Registry of active Phase 1 and planned Phase 2 tasks and classifier engines."""

    def list_tasks(self) -> tuple[TaskSpec, ...]: ...

    def get_task(self, task_id: str) -> TaskSpec: ...

    def create_engine(self, task_id: str, engine_name: str) -> ClassifierEngine: ...


class ArtifactStore(Protocol):
    """Filesystem artifact manager with SHA-256 integrity verification."""

    def save_run_artifacts(
        self,
        run_id: str,
        *,
        engine: ClassifierEngine,
        preprocessor_arrays: Mapping[str, NDArray[np.float64]],
        metadata: Mapping[str, object],
    ) -> tuple[str, str]: ...

    def load_run_artifacts(
        self,
        artifact_dir: str,
        *,
        expected_sha256: str,
    ) -> tuple[Path, dict[str, NDArray[np.float64]], dict[str, object]]: ...


class ExperimentRepository(Protocol):
    """Persistent SQLite storage port for tasks and experiment run records."""

    def sync_tasks(self, tasks: tuple[TaskSpec, ...]) -> None: ...

    def save_run(self, record: ExperimentRunRecord) -> None: ...

    def get_run(self, run_id: str) -> ExperimentRunRecord | None: ...

    def list_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[ExperimentRunRecord, ...]: ...

    def count_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
    ) -> int: ...

    def list_comparison_group_ids(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[str, ...]: ...

    def count_comparison_groups(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
    ) -> int: ...
