"""FastAPI `/api/v1` router for health, tasks, runs, comparisons, samples, and live inference."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated, Literal, cast

from fastapi import APIRouter, Depends, File, Form, Query, Request, Response, UploadFile

from deep_neural_network.domain.errors import DatasetError, ValidationError
from deep_neural_network.domain.models import ExperimentRunRecord
from deep_neural_network.interfaces.api.errors import (
    ApiNotFoundError,
    UnsupportedMediaError,
    UploadTooLargeError,
)
from deep_neural_network.interfaces.api.samples import SampleFaceCatalog
from deep_neural_network.interfaces.api.schemas import (
    ComparisonDetailDto,
    ComparisonGroupListResponseDto,
    ComparisonSummaryDto,
    HealthResponseDto,
    InferenceResponseDto,
    PaginatedRunListResponseDto,
    RunDetailDto,
    SampleFaceListResponseDto,
    TaskListResponseDto,
    build_comparison_delta,
    to_inference_response_dto,
    to_run_detail_dto,
    to_run_summary_dto,
    to_task_spec_dto,
)
from deep_neural_network.interfaces.api.settings import ApiSettings
from deep_neural_network.interfaces.container import AppContainer

api_v1_router = APIRouter(prefix="/api/v1", tags=["v1"])


def get_container(request: Request) -> AppContainer:
    return cast(AppContainer, request.app.state.container)


def get_settings(request: Request) -> ApiSettings:
    return cast(ApiSettings, request.app.state.settings)


def get_sample_catalog(request: Request) -> SampleFaceCatalog:
    return cast(SampleFaceCatalog, request.app.state.sample_catalog)


def _sort_comparison_runs(runs: tuple[ExperimentRunRecord, ...]) -> list[ExperimentRunRecord]:
    order = {"numpy_mlp": 0, "pytorch_mlp": 1}
    return sorted(runs, key=lambda r: (order.get(r.engine, 99), r.created_at, r.run_id))


def _build_comparison_detail(
    group_id: str,
    runs: tuple[ExperimentRunRecord, ...],
) -> ComparisonDetailDto:
    if not runs:
        raise ApiNotFoundError(f"Comparison group '{group_id}' was not found.")
    ordered = _sort_comparison_runs(runs)
    details = [to_run_detail_dto(r) for r in ordered]
    anchor = details[0]
    return ComparisonDetailDto(
        comparison_group_id=group_id,
        task_id=anchor.task_id,
        dataset_source=anchor.dataset_source,
        dataset_id=anchor.dataset_id,
        seed=anchor.seed,
        created_at=max(r.created_at for r in ordered),
        config_summary=anchor.config,
        protocol=anchor.protocol,
        runs=details,
        delta=build_comparison_delta(ordered),
    )


@api_v1_router.get("/health", response_model=HealthResponseDto)
def get_health(
    container: Annotated[AppContainer, Depends(get_container)],
) -> HealthResponseDto:
    total_runs = container.experiment_service.count_runs()
    total_groups = container.experiment_service.count_comparison_groups()
    return HealthResponseDto(
        database_connected=True,
        total_runs=total_runs,
        total_comparison_groups=total_groups,
        timestamp_utc=datetime.now(UTC).isoformat(),
    )


@api_v1_router.get("/tasks", response_model=TaskListResponseDto)
def list_tasks(
    container: Annotated[AppContainer, Depends(get_container)],
) -> TaskListResponseDto:
    specs = container.experiment_service.list_tasks()
    items = [
        to_task_spec_dto(
            spec,
            run_count=container.experiment_service.count_runs(task_id=spec.task_id),
        )
        for spec in specs
    ]
    return TaskListResponseDto(items=items)


@api_v1_router.get("/runs", response_model=PaginatedRunListResponseDto)
def list_runs(
    container: Annotated[AppContainer, Depends(get_container)],
    task_id: Annotated[str | None, Query()] = None,
    engine: Annotated[str | None, Query()] = None,
    dataset_source: Annotated[str | None, Query()] = None,
    comparison_group_id: Annotated[str | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PaginatedRunListResponseDto:
    total = container.experiment_service.count_runs(
        task_id=task_id,
        comparison_group_id=comparison_group_id,
        engine=engine,
        dataset_source=dataset_source,
    )
    records = container.experiment_service.list_runs(
        task_id=task_id,
        comparison_group_id=comparison_group_id,
        engine=engine,
        dataset_source=dataset_source,
        limit=limit,
        offset=offset,
    )
    return PaginatedRunListResponseDto(
        total=total,
        limit=limit,
        offset=offset,
        items=[to_run_summary_dto(r) for r in records],
    )


@api_v1_router.get("/runs/{run_id}", response_model=RunDetailDto)
def get_run_detail(
    run_id: str,
    container: Annotated[AppContainer, Depends(get_container)],
) -> RunDetailDto:
    record = container.experiment_service.get_run(run_id)
    if record is None:
        raise ApiNotFoundError(f"Experiment run '{run_id}' was not found.")
    return to_run_detail_dto(record)


@api_v1_router.get("/comparisons", response_model=ComparisonGroupListResponseDto)
def list_comparisons(
    container: Annotated[AppContainer, Depends(get_container)],
    task_id: Annotated[str | None, Query()] = None,
    dataset_source: Annotated[str | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> ComparisonGroupListResponseDto:
    total = container.experiment_service.count_comparison_groups(
        task_id=task_id,
        dataset_source=dataset_source,
    )
    group_ids = container.experiment_service.list_comparison_group_ids(
        task_id=task_id,
        dataset_source=dataset_source,
        limit=limit,
        offset=offset,
    )
    items: list[ComparisonSummaryDto] = []
    for gid in group_ids:
        group_runs = _sort_comparison_runs(
            container.experiment_service.list_runs(comparison_group_id=gid, limit=10)
        )
        if not group_runs:
            continue
        by_eng = {r.engine: r for r in group_runs}
        anchor = group_runs[0]
        items.append(
            ComparisonSummaryDto(
                comparison_group_id=gid,
                task_id=anchor.task_id,
                dataset_source=anchor.dataset_source,
                dataset_id=anchor.dataset_id,
                seed=anchor.seed,
                created_at=max(r.created_at for r in group_runs),
                engines=[r.engine for r in group_runs],
                numpy_probe_accuracy=(
                    by_eng["numpy_mlp"].primary_accuracy if "numpy_mlp" in by_eng else None
                ),
                pytorch_probe_accuracy=(
                    by_eng["pytorch_mlp"].primary_accuracy if "pytorch_mlp" in by_eng else None
                ),
                delta=build_comparison_delta(group_runs),
            )
        )
    return ComparisonGroupListResponseDto(
        total=total,
        limit=limit,
        offset=offset,
        items=items,
    )


@api_v1_router.get("/comparisons/latest", response_model=ComparisonDetailDto)
def get_latest_comparison(
    container: Annotated[AppContainer, Depends(get_container)],
    task_id: Annotated[str | None, Query()] = None,
    dataset_source: Annotated[str | None, Query()] = None,
) -> ComparisonDetailDto:
    group_ids = container.experiment_service.list_comparison_group_ids(
        task_id=task_id,
        dataset_source=dataset_source,
        limit=1,
        offset=0,
    )
    if not group_ids:
        raise ApiNotFoundError("No paired comparison experiment groups found in repository.")
    gid = group_ids[0]
    runs = container.experiment_service.list_runs(comparison_group_id=gid, limit=10)
    return _build_comparison_detail(gid, runs)


@api_v1_router.get("/comparisons/{comparison_group_id}", response_model=ComparisonDetailDto)
def get_comparison_detail(
    comparison_group_id: str,
    container: Annotated[AppContainer, Depends(get_container)],
) -> ComparisonDetailDto:
    runs = container.experiment_service.list_runs(
        comparison_group_id=comparison_group_id,
        limit=10,
    )
    return _build_comparison_detail(comparison_group_id, runs)


@api_v1_router.get("/samples", response_model=SampleFaceListResponseDto)
def list_demo_samples(
    catalog: Annotated[SampleFaceCatalog, Depends(get_sample_catalog)],
    limit: Annotated[int, Query(ge=1, le=40)] = 12,
) -> SampleFaceListResponseDto:
    return SampleFaceListResponseDto(items=catalog.list_samples(limit=limit))


@api_v1_router.get("/samples/{sample_id}/image")
def get_demo_sample_image(
    sample_id: str,
    catalog: Annotated[SampleFaceCatalog, Depends(get_sample_catalog)],
) -> Response:
    png_bytes = catalog.get_sample_png_bytes(sample_id)
    return Response(content=png_bytes, media_type="image/png")


@api_v1_router.post("/infer", response_model=InferenceResponseDto)
async def infer_face_image(
    container: Annotated[AppContainer, Depends(get_container)],
    settings: Annotated[ApiSettings, Depends(get_settings)],
    file: Annotated[UploadFile, File(description="Face image file (PNG/JPEG/PGM/BMP)")],
    run_id: Annotated[str | None, Form()] = None,
    engine: Annotated[Literal["numpy_mlp", "pytorch_mlp"] | None, Form()] = None,
    top_k: Annotated[int, Form(ge=1, le=15)] = 5,
) -> InferenceResponseDto:
    try:
        content_type = (file.content_type or "").strip().lower()
        if (
            content_type
            and not content_type.startswith("image/")
            and content_type != "application/octet-stream"
        ):
            raise UnsupportedMediaError(content_type)

        raw_bytes = await file.read(settings.max_upload_bytes + 1)
    finally:
        await file.close()

    if len(raw_bytes) == 0:
        raise DatasetError("Uploaded image file is empty.")
    if len(raw_bytes) > settings.max_upload_bytes:
        raise UploadTooLargeError(settings.max_upload_bytes)

    cleaned_run_id = run_id.strip() if run_id and run_id.strip() else None
    target_record: ExperimentRunRecord | None = None
    if cleaned_run_id is not None:
        target_record = container.experiment_service.get_run(cleaned_run_id)
        if target_record is None:
            raise ApiNotFoundError(f"Experiment run '{cleaned_run_id}' was not found.")
        if target_record.status != "COMPLETED":
            raise ValidationError(
                f"Experiment run '{cleaned_run_id}' is not COMPLETED "
                f"(status={target_record.status})."
            )
    else:
        candidates = container.experiment_service.list_runs(engine=engine, limit=25)
        for item in candidates:
            if item.status == "COMPLETED":
                target_record = item
                break
        if target_record is None:
            qualifier = f" for engine='{engine}'" if engine else ""
            raise ApiNotFoundError(f"No completed experiment run found in repository{qualifier}.")

    output = container.inference_service.infer_from_bytes(
        raw_bytes,
        run_id=target_record.run_id,
        top_k=top_k,
    )
    return to_inference_response_dto(
        output,
        dataset_source=target_record.dataset_source,
        filename=file.filename,
    )
