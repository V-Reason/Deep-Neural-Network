"""Application inference service verifying artifact integrity and returning Top-K predictions."""

from __future__ import annotations

from pathlib import Path
import time
from typing import cast

import numpy as np

from deep_neural_network.domain.errors import (
    ArtifactIntegrityError,
    DatasetError,
    ValidationError,
)
from deep_neural_network.domain.models import (
    ActivationKind,
    DevicePolicy,
    ExperimentRunRecord,
    InferenceOutput,
    OptimizerKind,
    PredictionItem,
    TrainingConfig,
)
from deep_neural_network.domain.ports import (
    ArtifactStore,
    ExperimentRepository,
    ImageCodec,
    TaskEngineRegistry,
)
from deep_neural_network.domain.preprocessing import FeaturePreprocessor, PreprocessorState


class InferenceService:
    """Loads verified run artifacts and performs single-face Top-K inference with preview."""

    def __init__(
        self,
        *,
        registry: TaskEngineRegistry,
        repository: ExperimentRepository,
        artifact_store: ArtifactStore,
        image_codec: ImageCodec,
    ) -> None:
        self._registry = registry
        self._repository = repository
        self._artifact_store = artifact_store
        self._image_codec = image_codec

    def infer_from_path(
        self,
        image_path: Path,
        *,
        run_id: str | None = None,
        top_k: int = 5,
    ) -> InferenceOutput:
        if not image_path.is_file():
            raise DatasetError(f"Inference image file does not exist: {image_path}")
        try:
            raw_bytes = image_path.read_bytes()
        except OSError as exc:
            raise DatasetError(f"Failed to read inference image {image_path}: {exc}") from exc
        return self.infer_from_bytes(raw_bytes, run_id=run_id, top_k=top_k)

    def infer_from_bytes(
        self,
        raw_bytes: bytes,
        *,
        run_id: str | None = None,
        top_k: int = 5,
    ) -> InferenceOutput:
        if top_k < 1:
            raise ValidationError(f"top_k must be >= 1, got {top_k}.")

        record = self._resolve_run(run_id)
        weights_path, prep_arrays, meta = self._artifact_store.load_run_artifacts(
            record.artifact_dir,
            expected_sha256=record.artifact_sha256,
        )
        prep_state = PreprocessorState.from_arrays(prep_arrays)
        num_classes, class_subject_ids, training_config = self._parse_metadata(meta, record)

        face_64x64 = self._image_codec.decode_face_64x64(raw_bytes)
        preview_b64 = self._image_codec.encode_preview_png_base64(face_64x64)
        x_feat = FeaturePreprocessor.transform(face_64x64[np.newaxis, :, :], prep_state)

        engine = self._registry.create_engine(record.task_id, record.engine)
        engine.load_weights(
            weights_path,
            input_dim=prep_state.output_dim,
            num_classes=num_classes,
            config=training_config,
        )

        t0 = time.perf_counter()
        probs = engine.predict_proba(x_feat)[0]
        latency_ms = (time.perf_counter() - t0) * 1000.0

        k = min(top_k, len(class_subject_ids))
        top_indices = np.argsort(-probs)[:k]
        top_items = tuple(
            PredictionItem(
                rank=rank_idx + 1,
                class_index=int(cls_idx),
                subject_id=class_subject_ids[int(cls_idx)],
                confidence=float(probs[int(cls_idx)]),
            )
            for rank_idx, cls_idx in enumerate(top_indices)
        )
        best = top_items[0]
        return InferenceOutput(
            run_id=record.run_id,
            task_id=record.task_id,
            engine=record.engine,
            predicted_class_index=best.class_index,
            predicted_subject_id=best.subject_id,
            confidence=best.confidence,
            latency_ms=latency_ms,
            top_k=top_items,
            preprocessed_preview_png_base64=preview_b64,
        )

    def _resolve_run(self, run_id: str | None) -> ExperimentRunRecord:
        if run_id is not None:
            record = self._repository.get_run(run_id)
            if record is None:
                raise ValidationError(f"Run '{run_id}' was not found in repository.")
            if record.status != "COMPLETED":
                raise ValidationError(f"Run '{run_id}' is not COMPLETED (status={record.status}).")
            return record

        recent = self._repository.list_runs(limit=25)
        for item in recent:
            if item.status == "COMPLETED":
                return item
        raise ValidationError("No COMPLETED experiment runs found in repository for inference.")

    @staticmethod
    def _parse_metadata(
        meta: dict[str, object],
        record: ExperimentRunRecord,
    ) -> tuple[int, tuple[str, ...], TrainingConfig]:
        raw_subjects = meta.get("class_subject_ids")
        raw_num_classes = meta.get("num_classes")
        raw_cfg = meta.get("training_config")
        if (
            not isinstance(raw_subjects, list)
            or not all(isinstance(s, str) for s in raw_subjects)
            or not isinstance(raw_num_classes, int)
            or not isinstance(raw_cfg, dict)
        ):
            raise ArtifactIntegrityError(
                f"Corrupted metadata schema in artifacts for run '{record.run_id}'."
            )
        if len(raw_subjects) != raw_num_classes or raw_num_classes < 2:
            raise ArtifactIntegrityError("Metadata class_subject_ids count mismatch.")

        training_cfg = TrainingConfig(
            engine=str(raw_cfg.get("engine", record.engine)),
            hidden_dim=int(raw_cfg["hidden_dim"]),
            activation=cast(ActivationKind, str(raw_cfg["activation"])),
            optimizer=cast(OptimizerKind, str(raw_cfg["optimizer"])),
            learning_rate=float(raw_cfg["learning_rate"]),
            weight_decay=float(raw_cfg["weight_decay"]),
            epochs=int(raw_cfg["epochs"]),
            batch_size=int(raw_cfg["batch_size"]),
            seed=int(raw_cfg["seed"]),
            device=cast(DevicePolicy, str(raw_cfg.get("device", "auto"))),
        )
        return raw_num_classes, tuple(str(s) for s in raw_subjects), training_cfg
