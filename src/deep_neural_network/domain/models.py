"""Immutable domain entities and value objects shared across Phase 1 and Phase 2."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.errors import ValidationError

ActivationKind = Literal["relu", "tanh", "sigmoid"]
OptimizerKind = Literal["adam", "sgd_momentum"]
FeatureMode = Literal["pca", "raw_zscore"]
DatasetSource = Literal["olivetti", "directory"]
DevicePolicy = Literal["auto", "cpu", "cuda"]
TaskStatus = Literal["ACTIVE", "PLANNED"]

FACE_HEIGHT = 64
FACE_WIDTH = 64
FACE_FLAT_DIM = FACE_HEIGHT * FACE_WIDTH


@dataclass(frozen=True, slots=True)
class TaskSpec:
    """Metadata descriptor for an assignment task slot (Phase 1 active or Phase 2 planned)."""

    task_id: str
    phase: int
    title: str
    status: TaskStatus
    input_channels: int
    input_height: int
    input_width: int
    supported_engines: tuple[str, ...]
    description: str


@dataclass(frozen=True, slots=True)
class RawFaceDataset:
    """Normalized grayscale 64x64 face dataset in [0.0, 1.0]."""

    dataset_source: DatasetSource
    dataset_id: str
    images: NDArray[np.float32]  # shape: (N, 64, 64), float32 in [0, 1]
    labels: NDArray[np.int64]  # shape: (N,), values in 0..num_total_subjects-1
    subject_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.images.ndim != 3 or self.images.shape[1:] != (FACE_HEIGHT, FACE_WIDTH):
            raise ValidationError(
                f"Expected images shape (N, {FACE_HEIGHT}, {FACE_WIDTH}), got {self.images.shape}."
            )
        if self.labels.ndim != 1 or self.labels.shape[0] != self.images.shape[0]:
            raise ValidationError("Dataset labels length must match images count.")
        if len(self.subject_ids) == 0:
            raise ValidationError("Dataset subject_ids cannot be empty.")


@dataclass(frozen=True, slots=True)
class SamplingConfig:
    """Assignment 1 random gallery (10-15 subjects) and probe (5-10 subjects) protocol."""

    seed: int = 42
    gallery_size: int = 12
    probe_size: int = 8
    train_ratio: float = 0.7

    def __post_init__(self) -> None:
        if not (10 <= self.gallery_size <= 15):
            raise ValidationError(
                f"Assignment 1 requires gallery_size in [10, 15], got {self.gallery_size}."
            )
        if not (5 <= self.probe_size <= min(10, self.gallery_size)):
            raise ValidationError(
                "Assignment 1 requires probe_size in [5, min(10, gallery_size)], "
                f"got {self.probe_size}."
            )
        if not (0.5 <= self.train_ratio <= 0.85):
            raise ValidationError(
                "train_ratio must be in [0.5, 0.85] to preserve train/test split, "
                f"got {self.train_ratio}."
            )


@dataclass(frozen=True, slots=True)
class SampledSplit:
    """Zero-leakage stratified split produced by the Assignment 1 sampling engine."""

    class_subject_ids: tuple[str, ...]  # length K = gallery_size (local class 0..K-1)
    probe_class_indices: tuple[int, ...]  # length M = probe_size (subset of 0..K-1)
    x_train: NDArray[np.float32]  # (N_train, 64, 64)
    y_train: NDArray[np.int64]  # (N_train,) in 0..K-1
    x_gallery_test: NDArray[np.float32]  # (N_gallery_test, 64, 64) held-out across all K classes
    y_gallery_test: NDArray[np.int64]  # (N_gallery_test,) in 0..K-1
    x_probe_test: NDArray[np.float32]  # (N_probe_test, 64, 64) held-out for M probe subjects only
    y_probe_test: NDArray[np.int64]  # (N_probe_test,) in 0..K-1

    @property
    def num_classes(self) -> int:
        return len(self.class_subject_ids)

    @property
    def probe_subject_ids(self) -> tuple[str, ...]:
        return tuple(self.class_subject_ids[idx] for idx in self.probe_class_indices)


@dataclass(frozen=True, slots=True)
class FeatureConfig:
    """Feature extraction configuration fitted strictly on training images."""

    feature_mode: FeatureMode = "pca"
    pca_components: int = 48
    whiten: bool = True
    eps: float = 1e-6

    def __post_init__(self) -> None:
        if self.feature_mode not in ("pca", "raw_zscore"):
            raise ValidationError(f"Unsupported feature_mode: {self.feature_mode}.")
        if self.pca_components < 2:
            raise ValidationError(f"pca_components must be >= 2, got {self.pca_components}.")
        if self.eps <= 0.0:
            raise ValidationError("eps must be positive.")


@dataclass(frozen=True, slots=True)
class TrainingConfig:
    """Hyperparameters shared identically across NumPy and PyTorch shallow MLP engines."""

    engine: str = "numpy_mlp"
    hidden_dim: int = 64
    activation: ActivationKind = "relu"
    optimizer: OptimizerKind = "adam"
    learning_rate: float = 0.01
    weight_decay: float = 1e-3
    epochs: int = 250
    batch_size: int = 16
    seed: int = 42
    device: DevicePolicy = "auto"

    def __post_init__(self) -> None:
        if self.hidden_dim < 4:
            raise ValidationError(f"hidden_dim must be >= 4, got {self.hidden_dim}.")
        if self.activation not in ("relu", "tanh", "sigmoid"):
            raise ValidationError(f"Unsupported activation: {self.activation}.")
        if self.optimizer not in ("adam", "sgd_momentum"):
            raise ValidationError(f"Unsupported optimizer: {self.optimizer}.")
        if self.learning_rate <= 0.0:
            raise ValidationError("learning_rate must be > 0.")
        if self.weight_decay < 0.0:
            raise ValidationError("weight_decay must be >= 0.")
        if self.epochs < 1:
            raise ValidationError("epochs must be >= 1.")
        if self.batch_size < 1:
            raise ValidationError("batch_size must be >= 1.")


@dataclass(frozen=True, slots=True)
class EpochMetric:
    epoch: int
    train_loss: float
    train_accuracy: float
    eval_loss: float
    eval_accuracy: float


@dataclass(frozen=True, slots=True)
class SubjectMetric:
    class_index: int
    subject_id: str
    is_probe: bool
    precision: float
    recall: float
    f1: float
    support: int


@dataclass(frozen=True, slots=True)
class EvaluationMetrics:
    probe_accuracy: float
    probe_top3_accuracy: float
    full_gallery_accuracy: float
    macro_f1: float
    confusion_matrix: tuple[tuple[int, ...], ...]  # K x K matrix on probe set against all K classes
    per_subject_metrics: tuple[SubjectMetric, ...]


@dataclass(frozen=True, slots=True)
class TrainingOutput:
    epoch_history: tuple[EpochMetric, ...]
    parameter_count: int
    resolved_device: str
    train_duration_ms: float


@dataclass(frozen=True, slots=True)
class ExperimentRunRecord:
    """Complete persisted experiment run record (Phase 1 & Phase 2 compatible)."""

    run_id: str
    task_id: str
    comparison_group_id: str | None
    engine: str
    dataset_source: str
    dataset_id: str
    seed: int
    status: str
    device: str
    primary_metric_name: str
    primary_accuracy: float
    full_gallery_accuracy: float | None
    macro_f1: float
    train_duration_ms: float
    infer_latency_ms: float
    parameter_count: int
    config_json: str
    protocol_json: str
    metrics_json: str
    artifact_dir: str
    artifact_sha256: str
    created_at: str


@dataclass(frozen=True, slots=True)
class PredictionItem:
    rank: int
    class_index: int
    subject_id: str
    confidence: float


@dataclass(frozen=True, slots=True)
class InferenceOutput:
    run_id: str
    task_id: str
    engine: str
    predicted_class_index: int
    predicted_subject_id: str
    confidence: float
    latency_ms: float
    top_k: tuple[PredictionItem, ...]
    preprocessed_preview_png_base64: str
