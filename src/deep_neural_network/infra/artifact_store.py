"""Local filesystem artifact store with atomic staging and aggregate SHA-256 verification."""

from __future__ import annotations

from collections.abc import Mapping
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.errors import ArtifactIntegrityError, ValidationError
from deep_neural_network.domain.ports import ClassifierEngine


def _compute_dir_sha256(directory: Path) -> str:
    """Compute a deterministic aggregate SHA-256 over sorted file names and contents."""
    hasher = hashlib.sha256()
    files = sorted(
        (p for p in directory.iterdir() if p.is_file()),
        key=lambda p: p.name,
    )
    if not files:
        raise ArtifactIntegrityError(f"Artifact directory contains no files: {directory}")
    for file_path in files:
        hasher.update(file_path.name.encode("utf-8"))
        hasher.update(b"\x00")
        hasher.update(file_path.read_bytes())
        hasher.update(b"\x00")
    return hasher.hexdigest()


class LocalArtifactStore:
    """Stores weights, preprocessor.npz, and metadata.json per run with SHA-256 integrity."""

    def __init__(self, root_dir: Path) -> None:
        self._root_dir = root_dir
        self._root_dir.mkdir(parents=True, exist_ok=True)

    def save_run_artifacts(
        self,
        run_id: str,
        *,
        engine: ClassifierEngine,
        preprocessor_arrays: Mapping[str, NDArray[np.float64]],
        metadata: Mapping[str, object],
    ) -> tuple[str, str]:
        if not run_id or "/" in run_id or "\\" in run_id or ".." in run_id:
            raise ValidationError(f"Invalid run_id for artifact storage: '{run_id}'.")

        target_dir = self._root_dir / run_id
        if target_dir.exists():
            raise ArtifactIntegrityError(f"Artifact directory already exists for {run_id}.")

        staging_dir = self._root_dir / f".staging_{run_id}"
        if staging_dir.exists():
            shutil.rmtree(staging_dir)
        staging_dir.mkdir(parents=True, exist_ok=True)

        try:
            weights_path = staging_dir / engine.weights_filename
            engine.save_weights(weights_path)

            prep_path = staging_dir / "preprocessor.npz"
            np.savez_compressed(prep_path, allow_pickle=False, **dict(preprocessor_arrays))

            meta_path = staging_dir / "metadata.json"
            meta_path.write_text(
                json.dumps(dict(metadata), ensure_ascii=False, indent=2, sort_keys=True),
                encoding="utf-8",
            )

            aggregate_sha256 = _compute_dir_sha256(staging_dir)
            staging_dir.rename(target_dir)
        except Exception:
            if staging_dir.exists():
                shutil.rmtree(staging_dir, ignore_errors=True)
            raise

        return str(target_dir), aggregate_sha256

    def load_run_artifacts(
        self,
        artifact_dir: str,
        *,
        expected_sha256: str,
    ) -> tuple[Path, dict[str, NDArray[np.float64]], dict[str, object]]:
        dir_path = Path(artifact_dir)
        if not dir_path.is_dir():
            raise ArtifactIntegrityError(f"Artifact directory does not exist: {artifact_dir}")

        actual_sha256 = _compute_dir_sha256(dir_path)
        if actual_sha256 != expected_sha256:
            raise ArtifactIntegrityError(
                f"Artifact SHA-256 mismatch for {artifact_dir}: "
                f"expected {expected_sha256}, got {actual_sha256}."
            )

        meta_path = dir_path / "metadata.json"
        prep_path = dir_path / "preprocessor.npz"
        if not meta_path.is_file() or not prep_path.is_file():
            raise ArtifactIntegrityError(
                f"Missing metadata.json or preprocessor.npz in {artifact_dir}."
            )

        try:
            meta_obj = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise ArtifactIntegrityError(
                f"Failed to parse metadata.json in {artifact_dir}: {exc}"
            ) from exc
        if not isinstance(meta_obj, dict):
            raise ArtifactIntegrityError("metadata.json must decode to a JSON object.")

        engine_name = meta_obj.get("engine")
        weights_candidates = [
            dir_path / "weights.npz",
            dir_path / "weights.pt",
        ]
        if engine_name == "numpy_mlp":
            weights_path = dir_path / "weights.npz"
        elif engine_name == "pytorch_mlp":
            weights_path = dir_path / "weights.pt"
        else:
            existing = [p for p in weights_candidates if p.is_file()]
            if not existing:
                raise ArtifactIntegrityError(f"No weights file found in {artifact_dir}.")
            weights_path = existing[0]

        if not weights_path.is_file():
            raise ArtifactIntegrityError(f"Expected weights file missing: {weights_path}")

        try:
            with np.load(prep_path, allow_pickle=False) as data:
                prep_arrays = {key: data[key].astype(np.float64) for key in data.files}
        except Exception as exc:
            raise ArtifactIntegrityError(
                f"Failed to load preprocessor.npz from {prep_path}: {exc}"
            ) from exc

        return weights_path, prep_arrays, meta_obj
