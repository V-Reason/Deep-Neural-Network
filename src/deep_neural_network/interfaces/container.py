"""Single composition root wiring domain, application, and infrastructure adapters."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from deep_neural_network.application.experiment_service import ExperimentService
from deep_neural_network.application.inference_service import InferenceService
from deep_neural_network.infra.artifact_store import LocalArtifactStore
from deep_neural_network.infra.datasets import FaceDatasetProvider, PillowImageCodec
from deep_neural_network.infra.registry import DefaultTaskEngineRegistry
from deep_neural_network.infra.sqlite_repo import SqliteExperimentRepository


@dataclass(frozen=True, slots=True)
class AppContainer:
    """Assembled application services and infrastructure adapters."""

    experiment_service: ExperimentService
    inference_service: InferenceService
    repository: SqliteExperimentRepository
    artifact_store: LocalArtifactStore
    dataset_provider: FaceDatasetProvider
    image_codec: PillowImageCodec
    registry: DefaultTaskEngineRegistry


def build_container(
    *,
    db_path: Path | None = None,
    artifacts_dir: Path | None = None,
    cache_dir: Path | None = None,
) -> AppContainer:
    """Construct the application dependency graph with default or overridden storage paths."""
    resolved_db = db_path or Path("data/experiments.sqlite3")
    resolved_artifacts = artifacts_dir or Path("data/artifacts")
    resolved_cache = cache_dir or Path("data/cache")

    image_codec = PillowImageCodec()
    dataset_provider = FaceDatasetProvider(cache_dir=resolved_cache, image_codec=image_codec)
    registry = DefaultTaskEngineRegistry()
    repository = SqliteExperimentRepository(resolved_db)
    artifact_store = LocalArtifactStore(resolved_artifacts)

    experiment_service = ExperimentService(
        dataset_provider=dataset_provider,
        registry=registry,
        repository=repository,
        artifact_store=artifact_store,
    )
    inference_service = InferenceService(
        registry=registry,
        repository=repository,
        artifact_store=artifact_store,
        image_codec=image_codec,
    )
    return AppContainer(
        experiment_service=experiment_service,
        inference_service=inference_service,
        repository=repository,
        artifact_store=artifact_store,
        dataset_provider=dataset_provider,
        image_codec=image_codec,
        registry=registry,
    )
