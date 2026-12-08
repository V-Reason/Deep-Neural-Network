"""Integration tests for CLI -> Application -> SQLite -> ArtifactStore -> Inference."""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
import pytest

from deep_neural_network.interfaces.cli import main as cli_main


def test_full_offline_cli_sqlite_and_tamper_detection(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    db_path = tmp_path / "experiments.sqlite3"
    artifacts_dir = tmp_path / "artifacts"
    cache_dir = tmp_path / "cache"
    sample_dir = tmp_path / "offline_faces"

    common_args = [
        "--db-path",
        str(db_path),
        "--artifacts-dir",
        str(artifacts_dir),
        "--cache-dir",
        str(cache_dir),
        "--format",
        "json",
    ]

    # 1. tasks
    assert cli_main(["tasks", *common_args]) == 0
    tasks_payload = json.loads(capsys.readouterr().out)
    task_ids = {t["task_id"]: t["status"] for t in tasks_payload["tasks"]}
    assert task_ids == {
        "assgts_1_shallow_face": "ACTIVE",
        "assgts_2_deep_vision": "PLANNED",
    }

    # 2. export-offline-sample
    assert (
        cli_main(
            [
                "export-offline-sample",
                *common_args,
                "--out-dir",
                str(sample_dir),
                "--num-subjects",
                "16",
                "--images-per-subject",
                "10",
                "--seed",
                "42",
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert (sample_dir / "s00" / "img_00.png").is_file()

    # 3. paired comparison
    assert (
        cli_main(
            [
                "compare",
                *common_args,
                "--dataset-source",
                "directory",
                "--data-dir",
                str(sample_dir),
                "--seed",
                "42",
                "--gallery-size",
                "12",
                "--probe-size",
                "8",
                "--pca-components",
                "32",
                "--epochs",
                "100",
                "--device",
                "cpu",
            ]
        )
        == 0
    )
    compare_payload = json.loads(capsys.readouterr().out)
    group_id = compare_payload["comparison_group_id"]
    runs = compare_payload["runs"]
    assert len(runs) == 2
    assert {r["engine"] for r in runs} == {"numpy_mlp", "pytorch_mlp"}
    for run in runs:
        assert run["comparison_group_id"] == group_id
        assert run["primary_accuracy"] >= 0.75
        assert len(run["artifact_sha256"]) == 64

    # 4. runs & show-run
    assert cli_main(["runs", *common_args, "--comparison-group-id", group_id]) == 0
    runs_payload = json.loads(capsys.readouterr().out)
    assert len(runs_payload["runs"]) == 2

    target_run = runs[0]
    assert cli_main(["show-run", target_run["run_id"], *common_args]) == 0
    show_payload = json.loads(capsys.readouterr().out)
    assert show_payload["run"]["run_id"] == target_run["run_id"]

    # 5. infer for both engines
    test_image = sample_dir / "s00" / "img_00.png"
    for run in runs:
        assert (
            cli_main(
                [
                    "infer",
                    *common_args,
                    "--image",
                    str(test_image),
                    "--run-id",
                    run["run_id"],
                    "--top-k",
                    "5",
                ]
            )
            == 0
        )
        infer_payload = json.loads(capsys.readouterr().out)
        assert len(infer_payload["top_k"]) == 5
        assert infer_payload["engine"] == run["engine"]
        preview_bytes = base64.b64decode(infer_payload["preprocessed_preview_png_base64"])
        with Image.open(io.BytesIO(preview_bytes)) as preview_img:
            assert preview_img.size == (64, 64)

    # 6. Tamper artifact and verify SHA-256 rejection returns exit code 2
    tampered_meta = Path(target_run["artifact_dir"]) / "metadata.json"
    tampered_meta.write_text(tampered_meta.read_text(encoding="utf-8") + " ", encoding="utf-8")
    exit_code = cli_main(
        [
            "infer",
            *common_args,
            "--image",
            str(test_image),
            "--run-id",
            target_run["run_id"],
        ]
    )
    err_text = capsys.readouterr().err
    assert exit_code == 2
    assert "SHA-256 mismatch" in err_text


def test_olivetti_local_npz_import_and_cli_domain_error_exit_code(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rng = np.random.default_rng(7)
    images = rng.uniform(0.0, 1.0, size=(160, 64, 64)).astype(np.float32)
    labels = np.repeat(np.arange(16, dtype=np.int64), 10)
    local_npz = tmp_path / "local_olivetti.npz"
    np.savez_compressed(local_npz, images=images, labels=labels)

    db_path = tmp_path / "olivetti.sqlite3"
    artifacts_dir = tmp_path / "artifacts"
    cache_dir = tmp_path / "cache"

    assert (
        cli_main(
            [
                "train",
                "--db-path",
                str(db_path),
                "--artifacts-dir",
                str(artifacts_dir),
                "--cache-dir",
                str(cache_dir),
                "--format",
                "json",
                "--engine",
                "numpy_mlp",
                "--dataset-source",
                "olivetti",
                "--npz-path",
                str(local_npz),
                "--epochs",
                "5",
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert (cache_dir / "olivetti_faces.npz").is_file()

    # Invalid gallery size triggers DomainError -> exit code 2
    code = cli_main(
        [
            "train",
            "--db-path",
            str(db_path),
            "--artifacts-dir",
            str(artifacts_dir),
            "--cache-dir",
            str(cache_dir),
            "--gallery-size",
            "5",
        ]
    )
    assert code == 2
    assert "gallery_size" in capsys.readouterr().err
