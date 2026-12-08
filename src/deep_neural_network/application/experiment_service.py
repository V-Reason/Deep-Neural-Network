"""Use-case orchestration for single runs and fair NumPy vs PyTorch paired comparisons."""

from __future__ import annotations

from dataclasses import asdict
from datetime import UTC, datetime
import json
from pathlib import Path
import time
import uuid

from deep_neural_network.application.sampling import (
    compute_evaluation_metrics,
    sample_assignment1_split,
)
from deep_neural_network.domain.models import (
    DatasetSource,
    ExperimentRunRecord,
    FeatureConfig,
    RawFaceDataset,
    SampledSplit,
    SamplingConfig,
    TaskSpec,
    TrainingConfig,
)
from deep_neural_network.domain.ports import (
    ArtifactStore,
    DatasetProvider,
    ExperimentRepository,
    TaskEngineRegistry,
)
from deep_neural_network.domain.preprocessing import FeaturePreprocessor, PreprocessorState

PHASE1_TASK_ID = "assgts_1_shallow_face"


class ExperimentService:
    """Application service orchestrating training, paired comparison, and run queries."""

    def __init__(
        self,
        *,
        dataset_provider: DatasetProvider,
        registry: TaskEngineRegistry,
        repository: ExperimentRepository,
        artifact_store: ArtifactStore,
    ) -> None:
        self._dataset_provider = dataset_provider
        self._registry = registry
        self._repository = repository
        self._artifact_store = artifact_store
        self._repository.sync_tasks(self._registry.list_tasks())

    def list_tasks(self) -> tuple[TaskSpec, ...]:
        return self._registry.list_tasks()

    def list_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[ExperimentRunRecord, ...]:
        return self._repository.list_runs(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            dataset_source=dataset_source,
            limit=limit,
            offset=offset,
        )

    def count_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
    ) -> int:
        return self._repository.count_runs(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            dataset_source=dataset_source,
        )

    def list_comparison_group_ids(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[str, ...]:
        return self._repository.list_comparison_group_ids(
            task_id=task_id,
            dataset_source=dataset_source,
            limit=limit,
            offset=offset,
        )

    def count_comparison_groups(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
    ) -> int:
        return self._repository.count_comparison_groups(
            task_id=task_id,
            dataset_source=dataset_source,
        )

    def get_run(self, run_id: str) -> ExperimentRunRecord | None:
        return self._repository.get_run(run_id)

    def train_single(
        self,
        *,
        dataset_source: DatasetSource,
        sampling_config: SamplingConfig,
        feature_config: FeatureConfig,
        training_config: TrainingConfig,
        data_dir: Path | None = None,
        npz_path: Path | None = None,
        comparison_group_id: str | None = None,
    ) -> ExperimentRunRecord:
        dataset = self._dataset_provider.load(dataset_source, data_dir=data_dir, npz_path=npz_path)
        split = sample_assignment1_split(dataset, sampling_config)
        prep_state = FeaturePreprocessor.fit(split.x_train, feature_config)
        return self._execute_on_prepared_split(
            dataset=dataset,
            split=split,
            prep_state=prep_state,
            sampling_config=sampling_config,
            feature_config=feature_config,
            training_config=training_config,
            comparison_group_id=comparison_group_id,
        )

    def run_paired_comparison(
        self,
        *,
        dataset_source: DatasetSource,
        sampling_config: SamplingConfig,
        feature_config: FeatureConfig,
        base_training_config: TrainingConfig,
        data_dir: Path | None = None,
        npz_path: Path | None = None,
    ) -> tuple[ExperimentRunRecord, ExperimentRunRecord]:
        """Run numpy_mlp and pytorch_mlp on the exact same sampled subjects and fitted PCA state."""
        dataset = self._dataset_provider.load(dataset_source, data_dir=data_dir, npz_path=npz_path)
        split = sample_assignment1_split(dataset, sampling_config)
        prep_state = FeaturePreprocessor.fit(split.x_train, feature_config)
        group_id = f"cmp_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"

        numpy_cfg = TrainingConfig(
            engine="numpy_mlp",
            hidden_dim=base_training_config.hidden_dim,
            activation=base_training_config.activation,
            optimizer=base_training_config.optimizer,
            learning_rate=base_training_config.learning_rate,
            weight_decay=base_training_config.weight_decay,
            epochs=base_training_config.epochs,
            batch_size=base_training_config.batch_size,
            seed=base_training_config.seed,
            device="cpu",
        )
        pytorch_cfg = TrainingConfig(
            engine="pytorch_mlp",
            hidden_dim=base_training_config.hidden_dim,
            activation=base_training_config.activation,
            optimizer=base_training_config.optimizer,
            learning_rate=base_training_config.learning_rate,
            weight_decay=base_training_config.weight_decay,
            epochs=base_training_config.epochs,
            batch_size=base_training_config.batch_size,
            seed=base_training_config.seed,
            device=base_training_config.device,
        )
        rec_numpy = self._execute_on_prepared_split(
            dataset=dataset,
            split=split,
            prep_state=prep_state,
            sampling_config=sampling_config,
            feature_config=feature_config,
            training_config=numpy_cfg,
            comparison_group_id=group_id,
        )
        rec_torch = self._execute_on_prepared_split(
            dataset=dataset,
            split=split,
            prep_state=prep_state,
            sampling_config=sampling_config,
            feature_config=feature_config,
            training_config=pytorch_cfg,
            comparison_group_id=group_id,
        )
        return rec_numpy, rec_torch

    def _execute_on_prepared_split(
        self,
        *,
        dataset: RawFaceDataset,
        split: SampledSplit,
        prep_state: PreprocessorState,
        sampling_config: SamplingConfig,
        feature_config: FeatureConfig,
        training_config: TrainingConfig,
        comparison_group_id: str | None,
    ) -> ExperimentRunRecord:
        x_train_feat = FeaturePreprocessor.transform(split.x_train, prep_state)
        x_probe_feat = FeaturePreprocessor.transform(split.x_probe_test, prep_state)
        x_gallery_feat = FeaturePreprocessor.transform(split.x_gallery_test, prep_state)

        engine = self._registry.create_engine(PHASE1_TASK_ID, training_config.engine)
        train_out = engine.fit(
            x_train_feat,
            split.y_train,
            x_probe_feat,
            split.y_probe_test,
            split.num_classes,
            training_config,
        )

        t0 = time.perf_counter()
        probe_proba = engine.predict_proba(x_probe_feat)
        infer_elapsed_ms = (time.perf_counter() - t0) * 1000.0
        per_sample_infer_ms = infer_elapsed_ms / float(max(x_probe_feat.shape[0], 1))
        gallery_proba = engine.predict_proba(x_gallery_feat)

        eval_metrics = compute_evaluation_metrics(
            y_probe_true=split.y_probe_test,
            probe_proba=probe_proba,
            y_gallery_true=split.y_gallery_test,
            gallery_proba=gallery_proba,
            class_subject_ids=split.class_subject_ids,
            probe_class_indices=split.probe_class_indices,
        )

        now_utc = datetime.now(UTC)
        ts_str = now_utc.strftime("%Y%m%d_%H%M%S")
        run_id = f"run_{ts_str}_{training_config.engine}_{uuid.uuid4().hex[:6]}"
        combined_cfg = {
            "sampling": asdict(sampling_config),
            "feature": {
                **asdict(feature_config),
                "effective_output_dim": prep_state.output_dim,
            },
            "training": asdict(training_config),
        }
        protocol_payload = {
            "class_subject_ids": list(split.class_subject_ids),
            "probe_class_indices": list(split.probe_class_indices),
            "selected_gallery_subjects": list(split.class_subject_ids),
            "selected_probe_subjects": list(split.probe_subject_ids),
            "train_sample_count": int(split.x_train.shape[0]),
            "probe_sample_count": int(split.x_probe_test.shape[0]),
            "gallery_test_sample_count": int(split.x_gallery_test.shape[0]),
        }
        metrics_payload = {
            "probe_accuracy": eval_metrics.probe_accuracy,
            "probe_top3_accuracy": eval_metrics.probe_top3_accuracy,
            "full_gallery_accuracy": eval_metrics.full_gallery_accuracy,
            "macro_f1": eval_metrics.macro_f1,
            "confusion_matrix": [list(r) for r in eval_metrics.confusion_matrix],
            "per_subject_metrics": [asdict(m) for m in eval_metrics.per_subject_metrics],
            "epoch_history": [asdict(e) for e in train_out.epoch_history],
        }
        artifact_metadata: dict[str, object] = {
            "run_id": run_id,
            "task_id": PHASE1_TASK_ID,
            "engine": training_config.engine,
            "input_dim": prep_state.output_dim,
            "num_classes": split.num_classes,
            "class_subject_ids": list(split.class_subject_ids),
            "training_config": asdict(training_config),
        }
        artifact_dir, artifact_sha256 = self._artifact_store.save_run_artifacts(
            run_id,
            engine=engine,
            preprocessor_arrays=prep_state.to_arrays(),
            metadata=artifact_metadata,
        )

        record = ExperimentRunRecord(
            run_id=run_id,
            task_id=PHASE1_TASK_ID,
            comparison_group_id=comparison_group_id,
            engine=training_config.engine,
            dataset_source=dataset.dataset_source,
            dataset_id=dataset.dataset_id,
            seed=sampling_config.seed,
            status="COMPLETED",
            device=train_out.resolved_device,
            primary_metric_name="probe_accuracy",
            primary_accuracy=eval_metrics.probe_accuracy,
            full_gallery_accuracy=eval_metrics.full_gallery_accuracy,
            macro_f1=eval_metrics.macro_f1,
            train_duration_ms=train_out.train_duration_ms,
            infer_latency_ms=per_sample_infer_ms,
            parameter_count=train_out.parameter_count,
            config_json=json.dumps(combined_cfg, ensure_ascii=False),
            protocol_json=json.dumps(protocol_payload, ensure_ascii=False),
            metrics_json=json.dumps(metrics_payload, ensure_ascii=False),
            artifact_dir=artifact_dir,
            artifact_sha256=artifact_sha256,
            created_at=now_utc.isoformat(),
        )
        self._repository.save_run(record)
        return record
