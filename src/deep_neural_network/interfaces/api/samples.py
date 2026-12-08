"""Read-only demo face sample catalog with strict allowlist ID resolution (zero path traversal)."""

from __future__ import annotations

import base64
from pathlib import Path
import re

import numpy as np

from deep_neural_network.domain.ports import ImageCodec
from deep_neural_network.infra.datasets import ALLOWED_IMAGE_EXTENSIONS
from deep_neural_network.interfaces.api.errors import ApiNotFoundError
from deep_neural_network.interfaces.api.schemas import SampleFaceItemDto

_OLIVETTI_ID_RE = re.compile(r"^olivetti-(\d{1,3})$")
_OFFLINE_ID_RE = re.compile(r"^offline-([A-Za-z0-9_-]{1,32})-([A-Za-z0-9_.-]{1,64})$")


class SampleFaceCatalog:
    """Serves read-only test face thumbnails from local Olivetti cache or offline directory."""

    def __init__(
        self,
        *,
        cache_dir: Path,
        samples_dir: Path,
        image_codec: ImageCodec,
    ) -> None:
        self._cache_dir = cache_dir
        self._samples_dir = samples_dir
        self._image_codec = image_codec

    def list_samples(self, *, limit: int = 12) -> list[SampleFaceItemDto]:
        items: list[SampleFaceItemDto] = []
        olivetti_npz = self._cache_dir / "olivetti_faces.npz"
        if olivetti_npz.is_file():
            items.extend(self._list_olivetti_samples(olivetti_npz, limit=limit))
        if len(items) < limit and self._samples_dir.is_dir():
            items.extend(self._list_directory_samples(self._samples_dir, limit=limit - len(items)))
        return items[:limit]

    def get_sample_png_bytes(self, sample_id: str) -> bytes:
        olivetti_match = _OLIVETTI_ID_RE.fullmatch(sample_id)
        if olivetti_match is not None:
            flat_idx = int(olivetti_match.group(1))
            olivetti_npz = self._cache_dir / "olivetti_faces.npz"
            if not olivetti_npz.is_file():
                raise ApiNotFoundError(f"Sample '{sample_id}' is unavailable (cache not found).")
            with np.load(olivetti_npz, allow_pickle=False) as data:
                images = np.asarray(data["images"], dtype=np.float32)
                if flat_idx < 0 or flat_idx >= images.shape[0]:
                    raise ApiNotFoundError(f"Sample index out of range: '{sample_id}'.")
                face = np.clip(images[flat_idx], 0.0, 1.0).astype(np.float32, copy=False)
            b64 = self._image_codec.encode_preview_png_base64(face)
            return base64.b64decode(b64)

        offline_match = _OFFLINE_ID_RE.fullmatch(sample_id)
        if offline_match is not None:
            subj_name, file_name = offline_match.group(1), offline_match.group(2)
            if ".." in file_name or Path(file_name).suffix.lower() not in ALLOWED_IMAGE_EXTENSIONS:
                raise ApiNotFoundError(f"Invalid sample identifier: '{sample_id}'.")
            base_resolved = self._samples_dir.resolve()
            candidate = (self._samples_dir / subj_name / file_name).resolve()
            if base_resolved not in candidate.parents or not candidate.is_file():
                raise ApiNotFoundError(f"Sample '{sample_id}' was not found.")
            face = self._image_codec.decode_face_64x64(candidate.read_bytes())
            b64 = self._image_codec.encode_preview_png_base64(face)
            return base64.b64decode(b64)

        raise ApiNotFoundError(f"Sample '{sample_id}' does not match any valid sample ID format.")

    def _list_olivetti_samples(self, npz_file: Path, *, limit: int) -> list[SampleFaceItemDto]:
        results: list[SampleFaceItemDto] = []
        with np.load(npz_file, allow_pickle=False) as data:
            images = np.asarray(data["images"], dtype=np.float32)
            raw_labels = data["labels"] if "labels" in data else data["target"]
            labels = np.asarray(raw_labels, dtype=np.int64)
            unique_lbls = np.unique(labels)
            for lbl in unique_lbls[:limit]:
                indices = np.flatnonzero(labels == lbl)
                if indices.size == 0:
                    continue
                chosen_idx = int(indices[-1])  # last pose per subject (typically held-out)
                face = np.clip(images[chosen_idx], 0.0, 1.0).astype(np.float32, copy=False)
                b64 = self._image_codec.encode_preview_png_base64(face)
                subj = f"olivetti_{int(lbl):02d}"
                sid = f"olivetti-{chosen_idx}"
                results.append(
                    SampleFaceItemDto(
                        sample_id=sid,
                        source="olivetti",
                        subject_id=subj,
                        label=f"{subj} (sample #{chosen_idx})",
                        image_url=f"/api/v1/samples/{sid}/image",
                        preview_png_base64=b64,
                    )
                )
        return results

    def _list_directory_samples(self, root_dir: Path, *, limit: int) -> list[SampleFaceItemDto]:
        results: list[SampleFaceItemDto] = []
        subj_dirs = sorted([p for p in root_dir.iterdir() if p.is_dir()], key=lambda p: p.name)
        for subj_dir in subj_dirs:
            if len(results) >= limit:
                break
            files = sorted(
                [
                    p
                    for p in subj_dir.iterdir()
                    if p.is_file() and p.suffix.lower() in ALLOWED_IMAGE_EXTENSIONS
                ],
                key=lambda p: p.name,
            )
            if not files:
                continue
            chosen = files[-1]
            face = self._image_codec.decode_face_64x64(chosen.read_bytes())
            b64 = self._image_codec.encode_preview_png_base64(face)
            sid = f"offline-{subj_dir.name}-{chosen.name}"
            results.append(
                SampleFaceItemDto(
                    sample_id=sid,
                    source="directory",
                    subject_id=subj_dir.name,
                    label=f"{subj_dir.name} ({chosen.name})",
                    image_url=f"/api/v1/samples/{sid}/image",
                    preview_png_base64=b64,
                )
            )
        return results
