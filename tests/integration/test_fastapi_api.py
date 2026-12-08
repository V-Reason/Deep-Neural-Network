"""Offline FastAPI TestClient integration tests for all `/api/v1/*` contracts."""

from __future__ import annotations

import base64
from dataclasses import dataclass
import io
from pathlib import Path

from fastapi.testclient import TestClient
import numpy as np
from PIL import Image
import pytest

from deep_neural_network.domain.models import FeatureConfig, SamplingConfig, TrainingConfig
from deep_neural_network.interfaces.api import ApiSettings, create_app
from deep_neural_network.interfaces.container import AppContainer, build_container


@dataclass(frozen=True, slots=True)
class SeededApiEnv:
    client: TestClient
    container: AppContainer
    settings: ApiSettings
    samples_dir: Path
    numpy_run_id: str
    pytorch_run_id: str
    comparison_group_id: str


@pytest.fixture()
def seeded_api_env(
    app_container: AppContainer,
    synthetic_dataset_dir: Path,
    tmp_path: Path,
) -> SeededApiEnv:
    """Populate an isolated container with one paired NumPy vs PyTorch comparison."""
    rec_np, rec_pt = app_container.experiment_service.run_paired_comparison(
        dataset_source="directory",
        data_dir=synthetic_dataset_dir,
        sampling_config=SamplingConfig(seed=42, gallery_size=12, probe_size=8, train_ratio=0.7),
        feature_config=FeatureConfig(feature_mode="pca", pca_components=32, whiten=True),
        base_training_config=TrainingConfig(
            engine="numpy_mlp",
            hidden_dim=32,
            activation="relu",
            optimizer="adam",
            learning_rate=0.01,
            weight_decay=1e-3,
            epochs=15,
            batch_size=16,
            seed=42,
            device="cpu",
        ),
    )
    settings = ApiSettings(
        db_path=tmp_path / "experiments.sqlite3",
        artifacts_dir=tmp_path / "artifacts",
        cache_dir=tmp_path / "cache",
        samples_dir=synthetic_dataset_dir,
        max_upload_bytes=1024 * 1024,
    )
    app = create_app(settings=settings, container=app_container)
    client = TestClient(app)
    assert rec_np.comparison_group_id is not None
    return SeededApiEnv(
        client=client,
        container=app_container,
        settings=settings,
        samples_dir=synthetic_dataset_dir,
        numpy_run_id=rec_np.run_id,
        pytorch_run_id=rec_pt.run_id,
        comparison_group_id=rec_np.comparison_group_id,
    )


def test_health_tasks_and_openapi_contract(seeded_api_env: SeededApiEnv) -> None:
    health_resp = seeded_api_env.client.get("/api/v1/health")
    assert health_resp.status_code == 200
    health = health_resp.json()
    assert health["status"] == "ok"
    assert health["database_connected"] is True
    assert health["active_phase"] == 1
    assert health["total_runs"] == 2
    assert health["total_comparison_groups"] == 1

    tasks_resp = seeded_api_env.client.get("/api/v1/tasks")
    assert tasks_resp.status_code == 200
    tasks = {item["task_id"]: item for item in tasks_resp.json()["items"]}
    assert tasks["assgts_1_shallow_face"]["status"] == "ACTIVE"
    assert tasks["assgts_1_shallow_face"]["run_count"] == 2
    assert tasks["assgts_2_deep_vision"]["status"] == "PLANNED"
    assert tasks["assgts_2_deep_vision"]["run_count"] == 0

    openapi_resp = seeded_api_env.client.get("/api/openapi.json")
    assert openapi_resp.status_code == 200
    openapi = openapi_resp.json()
    assert openapi["openapi"].startswith("3.")
    expected_paths = {
        "/api/v1/health",
        "/api/v1/tasks",
        "/api/v1/runs",
        "/api/v1/runs/{run_id}",
        "/api/v1/comparisons",
        "/api/v1/comparisons/latest",
        "/api/v1/comparisons/{comparison_group_id}",
        "/api/v1/samples",
        "/api/v1/samples/{sample_id}/image",
        "/api/v1/infer",
    }
    assert expected_paths.issubset(set(openapi["paths"].keys()))


def test_runs_filtering_pagination_and_detail_dtos(seeded_api_env: SeededApiEnv) -> None:
    list_resp = seeded_api_env.client.get("/api/v1/runs")
    assert list_resp.status_code == 200
    payload = list_resp.json()
    assert payload["total"] == 2
    assert len(payload["items"]) == 2

    filtered = seeded_api_env.client.get("/api/v1/runs", params={"engine": "numpy_mlp"}).json()
    assert filtered["total"] == 1
    assert filtered["items"][0]["run_id"] == seeded_api_env.numpy_run_id

    by_source = seeded_api_env.client.get(
        "/api/v1/runs",
        params={"dataset_source": "directory"},
    ).json()
    assert by_source["total"] == 2

    empty_source = seeded_api_env.client.get(
        "/api/v1/runs",
        params={"dataset_source": "olivetti"},
    ).json()
    assert empty_source["total"] == 0
    assert empty_source["items"] == []

    page1 = seeded_api_env.client.get("/api/v1/runs", params={"limit": 1, "offset": 0}).json()
    page2 = seeded_api_env.client.get("/api/v1/runs", params={"limit": 1, "offset": 1}).json()
    assert page1["total"] == 2
    assert page2["total"] == 2
    assert len(page1["items"]) == 1
    assert len(page2["items"]) == 1
    assert page1["items"][0]["run_id"] != page2["items"][0]["run_id"]

    detail_resp = seeded_api_env.client.get(f"/api/v1/runs/{seeded_api_env.pytorch_run_id}")
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert detail["engine"] == "pytorch_mlp"
    assert detail["config"]["training"]["epochs"] == 15
    assert detail["config"]["feature"]["effective_output_dim"] == 32
    assert len(detail["protocol"]["class_subject_ids"]) == 12
    assert len(detail["metrics"]["epoch_history"]) == 15
    assert len(detail["metrics"]["confusion_matrix"]) == 12
    assert len(detail["metrics"]["per_subject_metrics"]) == 12

    missing_resp = seeded_api_env.client.get("/api/v1/runs/run_nonexistent_id")
    assert missing_resp.status_code == 404
    assert missing_resp.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


def test_comparisons_list_latest_detail_and_not_found(
    seeded_api_env: SeededApiEnv,
    tmp_path: Path,
) -> None:
    list_resp = seeded_api_env.client.get("/api/v1/comparisons")
    assert list_resp.status_code == 200
    listed = list_resp.json()
    assert listed["total"] == 1
    item = listed["items"][0]
    assert item["comparison_group_id"] == seeded_api_env.comparison_group_id
    assert item["engines"] == ["numpy_mlp", "pytorch_mlp"]
    assert item["delta"]["numpy_run_id"] == seeded_api_env.numpy_run_id
    assert item["delta"]["pytorch_run_id"] == seeded_api_env.pytorch_run_id

    latest_resp = seeded_api_env.client.get("/api/v1/comparisons/latest")
    assert latest_resp.status_code == 200
    latest = latest_resp.json()
    assert latest["comparison_group_id"] == seeded_api_env.comparison_group_id
    assert [r["engine"] for r in latest["runs"]] == ["numpy_mlp", "pytorch_mlp"]
    assert latest["delta"]["train_speedup_numpy_over_pytorch"] is not None

    by_id_resp = seeded_api_env.client.get(
        f"/api/v1/comparisons/{seeded_api_env.comparison_group_id}"
    )
    assert by_id_resp.status_code == 200
    assert by_id_resp.json()["comparison_group_id"] == seeded_api_env.comparison_group_id

    unknown_resp = seeded_api_env.client.get("/api/v1/comparisons/cmp_does_not_exist")
    assert unknown_resp.status_code == 404
    assert unknown_resp.json()["error"]["code"] == "RESOURCE_NOT_FOUND"

    empty_root = tmp_path / "empty_repo"
    empty_container = build_container(
        db_path=empty_root / "experiments.sqlite3",
        artifacts_dir=empty_root / "artifacts",
        cache_dir=empty_root / "cache",
    )
    empty_settings = ApiSettings(
        db_path=empty_root / "experiments.sqlite3",
        artifacts_dir=empty_root / "artifacts",
        cache_dir=empty_root / "cache",
        samples_dir=empty_root / "samples",
    )
    empty_client = TestClient(create_app(settings=empty_settings, container=empty_container))
    assert empty_client.get("/api/v1/comparisons/latest").status_code == 404


def test_samples_catalog_olivetti_and_traversal_blocking(
    seeded_api_env: SeededApiEnv,
    tmp_path: Path,
) -> None:
    resp = seeded_api_env.client.get("/api/v1/samples", params={"limit": 5})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) == 5
    first = items[0]
    assert first["source"] == "directory"
    assert first["sample_id"].startswith("offline-")
    assert first["preview_png_base64"]

    img_resp = seeded_api_env.client.get(first["image_url"])
    assert img_resp.status_code == 200
    assert img_resp.headers["content-type"].startswith("image/png")
    with Image.open(io.BytesIO(img_resp.content)) as img:
        assert img.size == (64, 64)

    for bad_id in (
        "offline-..-secret.png",
        "offline-s00-..secret.png",
        "offline-s00-missing.png",
        "olivetti-999",
        "invalid_id",
    ):
        bad_resp = seeded_api_env.client.get(f"/api/v1/samples/{bad_id}/image")
        assert bad_resp.status_code == 404
        assert bad_resp.json()["error"]["code"] == "RESOURCE_NOT_FOUND"

    # Also verify cached olivetti_faces.npz sample listing and image retrieval
    oli_root = tmp_path / "olivetti_samples"
    cache_dir = oli_root / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(11)
    images = rng.uniform(0.0, 1.0, size=(30, 64, 64)).astype(np.float32)
    labels = np.repeat(np.arange(3, dtype=np.int64), 10)
    np.savez_compressed(cache_dir / "olivetti_faces.npz", images=images, labels=labels)

    oli_container = build_container(
        db_path=oli_root / "experiments.sqlite3",
        artifacts_dir=oli_root / "artifacts",
        cache_dir=cache_dir,
    )
    oli_settings = ApiSettings(
        db_path=oli_root / "experiments.sqlite3",
        artifacts_dir=oli_root / "artifacts",
        cache_dir=cache_dir,
        samples_dir=oli_root / "nonexistent_samples",
    )
    oli_client = TestClient(create_app(settings=oli_settings, container=oli_container))
    oli_list = oli_client.get("/api/v1/samples", params={"limit": 10}).json()["items"]
    assert len(oli_list) == 3
    assert oli_list[0]["source"] == "olivetti"
    assert oli_list[0]["sample_id"].startswith("olivetti-")
    oli_img_resp = oli_client.get(oli_list[0]["image_url"])
    assert oli_img_resp.status_code == 200
    with Image.open(io.BytesIO(oli_img_resp.content)) as oli_img:
        assert oli_img.size == (64, 64)


def test_infer_success_error_envelopes_cors_and_tamper_detection(
    seeded_api_env: SeededApiEnv,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sample_file = seeded_api_env.samples_dir / "s00" / "img_00.png"
    sample_bytes = sample_file.read_bytes()

    # 1. Explicit run_id inference
    resp_np = seeded_api_env.client.post(
        "/api/v1/infer",
        files={"file": ("face.png", sample_bytes, "image/png")},
        data={"run_id": seeded_api_env.numpy_run_id, "top_k": "5"},
    )
    assert resp_np.status_code == 200
    body_np = resp_np.json()
    assert body_np["run_id"] == seeded_api_env.numpy_run_id
    assert body_np["engine"] == "numpy_mlp"
    assert body_np["dataset_source"] == "directory"
    assert body_np["filename"] == "face.png"
    assert len(body_np["top_k"]) == 5
    preview_raw = base64.b64decode(body_np["preprocessed_preview_png_base64"])
    with Image.open(io.BytesIO(preview_raw)) as preview_img:
        assert preview_img.size == (64, 64)

    # 2. Auto-resolve latest run by engine
    resp_pt = seeded_api_env.client.post(
        "/api/v1/infer",
        files={"file": ("face.png", sample_bytes, "image/png")},
        data={"engine": "pytorch_mlp", "top_k": "3"},
    )
    assert resp_pt.status_code == 200
    assert resp_pt.json()["run_id"] == seeded_api_env.pytorch_run_id
    assert len(resp_pt.json()["top_k"]) == 3

    # 3. CORS preflight
    cors_resp = seeded_api_env.client.options(
        "/api/v1/infer",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert cors_resp.status_code == 200
    assert cors_resp.headers.get("access-control-allow-origin") == "http://localhost:5173"

    # 4. 400 Empty / corrupt image
    empty_resp = seeded_api_env.client.post(
        "/api/v1/infer",
        files={"file": ("empty.png", b"", "image/png")},
    )
    assert empty_resp.status_code == 400
    assert empty_resp.json()["error"]["code"] == "INVALID_IMAGE_DATA"

    corrupt_resp = seeded_api_env.client.post(
        "/api/v1/infer",
        files={"file": ("bad.png", b"not-a-valid-png", "image/png")},
    )
    assert corrupt_resp.status_code == 400
    assert corrupt_resp.json()["error"]["code"] == "INVALID_IMAGE_DATA"

    # 5. 404 Unknown run_id
    missing_run_resp = seeded_api_env.client.post(
        "/api/v1/infer",
        files={"file": ("face.png", sample_bytes, "image/png")},
        data={"run_id": "run_missing"},
    )
    assert missing_run_resp.status_code == 404
    assert missing_run_resp.json()["error"]["code"] == "RESOURCE_NOT_FOUND"

    # 6. 415 Unsupported media type
    mime_resp = seeded_api_env.client.post(
        "/api/v1/infer",
        files={"file": ("note.txt", b"hello", "text/plain")},
    )
    assert mime_resp.status_code == 415
    assert mime_resp.json()["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"

    # 7. 422 Request validation error (top_k=0)
    val_resp = seeded_api_env.client.post(
        "/api/v1/infer",
        files={"file": ("face.png", sample_bytes, "image/png")},
        data={"top_k": "0"},
    )
    assert val_resp.status_code == 422
    val_err = val_resp.json()["error"]
    assert val_err["code"] == "REQUEST_VALIDATION_ERROR"
    assert isinstance(val_err["details"], list)
    assert len(val_err["details"]) >= 1

    # 8. 413 Upload too large using custom ApiSettings limit
    tight_settings = ApiSettings(
        db_path=seeded_api_env.settings.db_path,
        artifacts_dir=seeded_api_env.settings.artifacts_dir,
        cache_dir=seeded_api_env.settings.cache_dir,
        samples_dir=seeded_api_env.settings.samples_dir,
        max_upload_bytes=128,
    )
    tight_client = TestClient(
        create_app(settings=tight_settings, container=seeded_api_env.container)
    )
    large_resp = tight_client.post(
        "/api/v1/infer",
        files={"file": ("big.png", b"x" * 256, "image/png")},
    )
    assert large_resp.status_code == 413
    assert large_resp.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"

    # 9. 409 Artifact SHA-256 tamper detection
    run_rec = seeded_api_env.container.experiment_service.get_run(seeded_api_env.numpy_run_id)
    assert run_rec is not None
    meta_file = Path(run_rec.artifact_dir) / "metadata.json"
    meta_file.write_text(meta_file.read_text(encoding="utf-8") + " ", encoding="utf-8")

    tamper_resp = seeded_api_env.client.post(
        "/api/v1/infer",
        files={"file": ("face.png", sample_bytes, "image/png")},
        data={"run_id": seeded_api_env.numpy_run_id},
    )
    assert tamper_resp.status_code == 409
    assert tamper_resp.json()["error"]["code"] == "ARTIFACT_INTEGRITY_ERROR"

    # 10. ApiSettings.from_env parsing check
    monkeypatch.setenv("DNN_CORS_ORIGINS", "http://localhost:5173, https://example.local")
    monkeypatch.setenv("DNN_MAX_UPLOAD_BYTES", "2048")
    monkeypatch.setenv("DNN_SAMPLES_DIR", str(tmp_path / "custom_samples"))
    env_cfg = ApiSettings.from_env()
    assert env_cfg.cors_origins == ("http://localhost:5173", "https://example.local")
    assert env_cfg.max_upload_bytes == 2048
    assert env_cfg.samples_dir == tmp_path / "custom_samples"
