"""Strongly-typed Pydantic v2 response DTOs and domain-to-HTTP mappers for `/api/v1/*`."""

from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from deep_neural_network import __version__
from deep_neural_network.domain.errors import ArtifactIntegrityError
from deep_neural_network.domain.models import (
    ExperimentRunRecord,
    InferenceOutput,
    TaskSpec,
    TaskStatus,
)


class _ApiDto(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ErrorDetailDto(_ApiDto):
    code: str = Field(..., description="Machine-readable error code.")
    message: str = Field(..., description="Human-readable diagnostic message.")
    details: list[dict[str, Any]] | None = Field(
        default=None,
        description="Optional structured field validation details.",
    )


class ErrorResponseDto(_ApiDto):
    error: ErrorDetailDto


class HealthResponseDto(_ApiDto):
    status: Literal["ok"] = "ok"
    service: str = "deep-neural-network-api"
    version: str = __version__
    active_phase: int = 1
    database_connected: bool
    total_runs: int
    total_comparison_groups: int
    timestamp_utc: str


class InputShapeDto(_ApiDto):
    channels: int
    height: int
    width: int


class TaskSpecDto(_ApiDto):
    task_id: str
    phase: int
    title: str
    status: TaskStatus
    input_shape: InputShapeDto
    supported_engines: list[str]
    description: str
    run_count: int


class TaskListResponseDto(_ApiDto):
    items: list[TaskSpecDto]


class SamplingConfigDto(_ApiDto):
    seed: int
    gallery_size: int
    probe_size: int
    train_ratio: float


class FeatureConfigDto(_ApiDto):
    feature_mode: str
    pca_components: int
    whiten: bool
    eps: float
    effective_output_dim: int


class TrainingConfigDto(_ApiDto):
    engine: str
    hidden_dim: int
    activation: str
    optimizer: str
    learning_rate: float
    weight_decay: float
    epochs: int
    batch_size: int
    seed: int
    device: str


class RunConfigDetailDto(_ApiDto):
    sampling: SamplingConfigDto
    feature: FeatureConfigDto
    training: TrainingConfigDto


class RunProtocolDto(_ApiDto):
    class_subject_ids: list[str]
    probe_class_indices: list[int]
    selected_gallery_subjects: list[str]
    selected_probe_subjects: list[str]
    train_sample_count: int
    probe_sample_count: int
    gallery_test_sample_count: int


class EpochMetricDto(_ApiDto):
    epoch: int
    train_loss: float
    train_accuracy: float
    eval_loss: float
    eval_accuracy: float


class SubjectMetricDto(_ApiDto):
    class_index: int
    subject_id: str
    is_probe: bool
    precision: float
    recall: float
    f1: float
    support: int


class RunMetricsDetailDto(_ApiDto):
    probe_accuracy: float
    probe_top3_accuracy: float
    full_gallery_accuracy: float
    macro_f1: float
    confusion_matrix: list[list[int]]
    per_subject_metrics: list[SubjectMetricDto]
    epoch_history: list[EpochMetricDto]


class RunSummaryDto(_ApiDto):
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
    gallery_size: int
    probe_size: int
    feature_mode: str
    effective_feature_dim: int
    hidden_dim: int
    activation: str
    optimizer: str
    epochs: int
    created_at: str


class PaginatedRunListResponseDto(_ApiDto):
    total: int
    limit: int
    offset: int
    items: list[RunSummaryDto]


class RunDetailDto(RunSummaryDto):
    artifact_dir: str
    artifact_sha256: str
    config: RunConfigDetailDto
    protocol: RunProtocolDto
    metrics: RunMetricsDetailDto


class ComparisonDeltaDto(_ApiDto):
    numpy_run_id: str | None
    pytorch_run_id: str | None
    probe_accuracy_diff_pytorch_minus_numpy: float | None
    macro_f1_diff_pytorch_minus_numpy: float | None
    train_speedup_numpy_over_pytorch: float | None
    higher_accuracy_engine: str | None
    faster_train_engine: str | None


class ComparisonSummaryDto(_ApiDto):
    comparison_group_id: str
    task_id: str
    dataset_source: str
    dataset_id: str
    seed: int
    created_at: str
    engines: list[str]
    numpy_probe_accuracy: float | None
    pytorch_probe_accuracy: float | None
    delta: ComparisonDeltaDto


class ComparisonGroupListResponseDto(_ApiDto):
    total: int
    limit: int
    offset: int
    items: list[ComparisonSummaryDto]


class ComparisonDetailDto(_ApiDto):
    comparison_group_id: str
    task_id: str
    dataset_source: str
    dataset_id: str
    seed: int
    created_at: str
    config_summary: RunConfigDetailDto
    protocol: RunProtocolDto
    runs: list[RunDetailDto]
    delta: ComparisonDeltaDto


class SampleFaceItemDto(_ApiDto):
    sample_id: str
    source: str
    subject_id: str
    label: str
    image_url: str
    preview_png_base64: str


class SampleFaceListResponseDto(_ApiDto):
    items: list[SampleFaceItemDto]


class PredictionItemDto(_ApiDto):
    rank: int
    class_index: int
    subject_id: str
    confidence: float


class InferenceResponseDto(_ApiDto):
    run_id: str
    task_id: str
    engine: str
    dataset_source: str
    predicted_class_index: int
    predicted_subject_id: str
    confidence: float
    latency_ms: float
    filename: str | None
    top_k: list[PredictionItemDto]
    preprocessed_preview_png_base64: str


def _parse_json_dict(raw: str, *, context: str) -> dict[str, Any]:
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ArtifactIntegrityError(f"Invalid persisted JSON in {context}: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ArtifactIntegrityError(f"Expected JSON object in {context}.")
    return parsed


def parse_run_config_dto(record: ExperimentRunRecord) -> RunConfigDetailDto:
    raw = _parse_json_dict(record.config_json, context=f"run '{record.run_id}' config_json")
    try:
        return RunConfigDetailDto.model_validate(raw)
    except Exception as exc:
        raise ArtifactIntegrityError(
            f"Persisted config_json schema mismatch for run '{record.run_id}': {exc}"
        ) from exc


def to_task_spec_dto(spec: TaskSpec, *, run_count: int) -> TaskSpecDto:
    return TaskSpecDto(
        task_id=spec.task_id,
        phase=spec.phase,
        title=spec.title,
        status=spec.status,
        input_shape=InputShapeDto(
            channels=spec.input_channels,
            height=spec.input_height,
            width=spec.input_width,
        ),
        supported_engines=list(spec.supported_engines),
        description=spec.description,
        run_count=run_count,
    )


def to_run_summary_dto(record: ExperimentRunRecord) -> RunSummaryDto:
    cfg = parse_run_config_dto(record)
    return RunSummaryDto(
        run_id=record.run_id,
        task_id=record.task_id,
        comparison_group_id=record.comparison_group_id,
        engine=record.engine,
        dataset_source=record.dataset_source,
        dataset_id=record.dataset_id,
        seed=record.seed,
        status=record.status,
        device=record.device,
        primary_metric_name=record.primary_metric_name,
        primary_accuracy=record.primary_accuracy,
        full_gallery_accuracy=record.full_gallery_accuracy,
        macro_f1=record.macro_f1,
        train_duration_ms=record.train_duration_ms,
        infer_latency_ms=record.infer_latency_ms,
        parameter_count=record.parameter_count,
        gallery_size=cfg.sampling.gallery_size,
        probe_size=cfg.sampling.probe_size,
        feature_mode=cfg.feature.feature_mode,
        effective_feature_dim=cfg.feature.effective_output_dim,
        hidden_dim=cfg.training.hidden_dim,
        activation=cfg.training.activation,
        optimizer=cfg.training.optimizer,
        epochs=cfg.training.epochs,
        created_at=record.created_at,
    )


def to_run_detail_dto(record: ExperimentRunRecord) -> RunDetailDto:
    summary = to_run_summary_dto(record)
    cfg = parse_run_config_dto(record)
    raw_proto = _parse_json_dict(
        record.protocol_json,
        context=f"run '{record.run_id}' protocol_json",
    )
    raw_metrics = _parse_json_dict(
        record.metrics_json,
        context=f"run '{record.run_id}' metrics_json",
    )
    try:
        proto = RunProtocolDto.model_validate(raw_proto)
        metrics = RunMetricsDetailDto.model_validate(raw_metrics)
    except Exception as exc:
        raise ArtifactIntegrityError(
            f"Persisted protocol/metrics schema mismatch for run '{record.run_id}': {exc}"
        ) from exc

    return RunDetailDto(
        **summary.model_dump(),
        artifact_dir=record.artifact_dir,
        artifact_sha256=record.artifact_sha256,
        config=cfg,
        protocol=proto,
        metrics=metrics,
    )


def build_comparison_delta(runs: list[ExperimentRunRecord]) -> ComparisonDeltaDto:
    by_engine = {r.engine: r for r in runs}
    np_run = by_engine.get("numpy_mlp")
    pt_run = by_engine.get("pytorch_mlp")
    if np_run is None or pt_run is None:
        return ComparisonDeltaDto(
            numpy_run_id=np_run.run_id if np_run else None,
            pytorch_run_id=pt_run.run_id if pt_run else None,
            probe_accuracy_diff_pytorch_minus_numpy=None,
            macro_f1_diff_pytorch_minus_numpy=None,
            train_speedup_numpy_over_pytorch=None,
            higher_accuracy_engine=None,
            faster_train_engine=None,
        )

    acc_diff = pt_run.primary_accuracy - np_run.primary_accuracy
    f1_diff = pt_run.macro_f1 - np_run.macro_f1
    speedup = (
        pt_run.train_duration_ms / np_run.train_duration_ms
        if np_run.train_duration_ms > 0.0
        else None
    )
    if abs(acc_diff) < 1e-9:
        higher_acc = "tie"
    else:
        higher_acc = "pytorch_mlp" if acc_diff > 0.0 else "numpy_mlp"
    faster = "numpy_mlp" if np_run.train_duration_ms <= pt_run.train_duration_ms else "pytorch_mlp"
    return ComparisonDeltaDto(
        numpy_run_id=np_run.run_id,
        pytorch_run_id=pt_run.run_id,
        probe_accuracy_diff_pytorch_minus_numpy=round(acc_diff, 6),
        macro_f1_diff_pytorch_minus_numpy=round(f1_diff, 6),
        train_speedup_numpy_over_pytorch=round(speedup, 4) if speedup is not None else None,
        higher_accuracy_engine=higher_acc,
        faster_train_engine=faster,
    )


def to_inference_response_dto(
    output: InferenceOutput,
    *,
    dataset_source: str,
    filename: str | None,
) -> InferenceResponseDto:
    return InferenceResponseDto(
        run_id=output.run_id,
        task_id=output.task_id,
        engine=output.engine,
        dataset_source=dataset_source,
        predicted_class_index=output.predicted_class_index,
        predicted_subject_id=output.predicted_subject_id,
        confidence=output.confidence,
        latency_ms=output.latency_ms,
        filename=filename,
        top_k=[
            PredictionItemDto(
                rank=item.rank,
                class_index=item.class_index,
                subject_id=item.subject_id,
                confidence=item.confidence,
            )
            for item in output.top_k
        ],
        preprocessed_preview_png_base64=output.preprocessed_preview_png_base64,
    )
