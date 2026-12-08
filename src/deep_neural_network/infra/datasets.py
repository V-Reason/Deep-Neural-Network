"""Dataset loading, Pillow image codec, and deterministic synthetic face export."""

from __future__ import annotations

import base64
import io
from pathlib import Path
from typing import cast

import numpy as np
from numpy.typing import NDArray
from PIL import Image, ImageDraw, UnidentifiedImageError
from sklearn.datasets import fetch_olivetti_faces

from deep_neural_network.domain.errors import DatasetError, ValidationError
from deep_neural_network.domain.models import (
    FACE_HEIGHT,
    FACE_WIDTH,
    DatasetSource,
    RawFaceDataset,
)
from deep_neural_network.domain.ports import ImageCodec

MAX_IMAGE_SIDE = 4096
ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".pgm", ".bmp"}


class PillowImageCodec:
    """Pillow-backed grayscale 64x64 decoder and PNG base64 preview encoder."""

    def decode_face_64x64(self, raw_bytes: bytes) -> NDArray[np.float32]:
        """Decode image bytes into a normalized (64, 64) float32 array in [0.0, 1.0]."""
        if not raw_bytes:
            raise DatasetError("Cannot decode empty image byte stream.")
        try:
            with Image.open(io.BytesIO(raw_bytes)) as img:
                width, height = img.size
                if width < 1 or height < 1 or width > MAX_IMAGE_SIDE or height > MAX_IMAGE_SIDE:
                    raise DatasetError(
                        f"Image dimensions ({width}x{height}) exceed allowed range "
                        f"[1, {MAX_IMAGE_SIDE}]."
                    )
                gray = img.convert("L").resize(
                    (FACE_WIDTH, FACE_HEIGHT),
                    Image.Resampling.BILINEAR,
                )
                arr = np.asarray(gray, dtype=np.float32) / 255.0
        except DatasetError:
            raise
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            raise DatasetError(f"Failed to decode image bytes: {exc}") from exc

        clipped: NDArray[np.float32] = np.clip(arr, 0.0, 1.0).astype(np.float32, copy=False)
        if clipped.shape != (FACE_HEIGHT, FACE_WIDTH) or not np.all(np.isfinite(clipped)):
            raise DatasetError("Decoded face tensor failed shape or finiteness checks.")
        return clipped

    def encode_preview_png_base64(self, face_64x64: NDArray[np.float32]) -> str:
        """Encode a (64, 64) float32 grayscale array into a single-line PNG Base64 string."""
        if face_64x64.shape != (FACE_HEIGHT, FACE_WIDTH):
            raise ValidationError(
                f"Expected ({FACE_HEIGHT}, {FACE_WIDTH}) face array, got {face_64x64.shape}."
            )
        uint8_img = np.clip(face_64x64 * 255.0, 0.0, 255.0).round().astype(np.uint8)
        pil_img = Image.fromarray(uint8_img, mode="L")
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode("ascii")


class FaceDatasetProvider:
    """DatasetProvider supporting cached/fetched Olivetti Faces and offline directories."""

    def __init__(
        self,
        *,
        cache_dir: Path,
        image_codec: ImageCodec | None = None,
    ) -> None:
        self._cache_dir = cache_dir
        self._image_codec: ImageCodec = image_codec or PillowImageCodec()

    def load(
        self,
        source: DatasetSource,
        *,
        data_dir: Path | None = None,
        npz_path: Path | None = None,
    ) -> RawFaceDataset:
        if source == "olivetti":
            return self._load_olivetti(npz_path=npz_path)
        if source == "directory":
            if data_dir is None:
                raise DatasetError("data_dir is required when dataset_source='directory'.")
            return self._load_directory(data_dir)
        raise ValidationError(f"Unsupported dataset_source: '{source}'.")

    def _load_olivetti(self, *, npz_path: Path | None = None) -> RawFaceDataset:
        cache_file = self._cache_dir / "olivetti_faces.npz"

        if npz_path is not None:
            dataset = self._read_olivetti_npz(npz_path, dataset_id=npz_path.stem)
            self._write_olivetti_cache(cache_file, dataset)
            return dataset

        if cache_file.exists():
            return self._read_olivetti_npz(cache_file, dataset_id="olivetti_faces")

        sklearn_home = self._cache_dir / "sklearn_cache"
        sklearn_home.mkdir(parents=True, exist_ok=True)
        try:
            bunch = fetch_olivetti_faces(data_home=str(sklearn_home), shuffle=False)
        except Exception as exc:
            raise DatasetError(
                f"Failed to fetch Olivetti Faces dataset and no cache at {cache_file}: {exc}"
            ) from exc

        images = np.asarray(bunch.images, dtype=np.float32)
        labels = np.asarray(bunch.target, dtype=np.int64)
        max_label = int(np.max(labels)) if labels.size > 0 else -1
        subject_ids = tuple(f"olivetti_{idx:02d}" for idx in range(max_label + 1))
        dataset = RawFaceDataset(
            dataset_source="olivetti",
            dataset_id="olivetti_faces",
            images=images,
            labels=labels,
            subject_ids=subject_ids,
        )
        self._write_olivetti_cache(cache_file, dataset)
        return dataset

    def _read_olivetti_npz(self, path: Path, *, dataset_id: str) -> RawFaceDataset:
        if not path.is_file():
            raise DatasetError(f"Olivetti .npz file not found: {path}")
        try:
            with np.load(path, allow_pickle=False) as data:
                if "images" not in data or ("labels" not in data and "target" not in data):
                    raise DatasetError(
                        f"Olivetti .npz {path} must contain 'images' and 'labels'/'target' arrays."
                    )
                images = np.asarray(data["images"], dtype=np.float32)
                raw_labels = data["labels"] if "labels" in data else data["target"]
                labels = np.asarray(raw_labels, dtype=np.int64)
                if "subject_ids" in data:
                    subject_ids = tuple(str(s) for s in data["subject_ids"].tolist())
                else:
                    max_lbl = int(np.max(labels)) if labels.size > 0 else -1
                    subject_ids = tuple(f"olivetti_{idx:02d}" for idx in range(max_lbl + 1))
        except DatasetError:
            raise
        except Exception as exc:
            raise DatasetError(f"Failed to load Olivetti .npz from {path}: {exc}") from exc

        if images.size > 0 and float(np.max(images)) > 1.0:
            images = images / 255.0
        images = np.clip(images, 0.0, 1.0).astype(np.float32, copy=False)
        return RawFaceDataset(
            dataset_source="olivetti",
            dataset_id=dataset_id,
            images=images,
            labels=labels,
            subject_ids=subject_ids,
        )

    def _write_olivetti_cache(self, cache_file: Path, dataset: RawFaceDataset) -> None:
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        subject_arr = np.asarray(dataset.subject_ids, dtype="U64")
        np.savez_compressed(
            cache_file,
            images=dataset.images,
            labels=dataset.labels,
            subject_ids=subject_arr,
        )

    def _load_directory(self, data_dir: Path) -> RawFaceDataset:
        if not data_dir.exists() or not data_dir.is_dir():
            raise DatasetError(f"Directory dataset path does not exist or is not a dir: {data_dir}")

        subject_dirs = sorted(
            [entry for entry in data_dir.iterdir() if entry.is_dir()],
            key=lambda p: p.name,
        )
        if not subject_dirs:
            raise DatasetError(f"No subject subdirectories found in {data_dir}.")

        decoded_images: list[NDArray[np.float32]] = []
        labels_list: list[int] = []
        subject_ids: list[str] = []

        for subj_dir in subject_dirs:
            img_files = sorted(
                [
                    p
                    for p in subj_dir.iterdir()
                    if p.is_file() and p.suffix.lower() in ALLOWED_IMAGE_EXTENSIONS
                ],
                key=lambda p: p.name,
            )
            if not img_files:
                continue
            cls_idx = len(subject_ids)
            subject_ids.append(subj_dir.name)
            for img_path in img_files:
                raw_bytes = img_path.read_bytes()
                face = self._image_codec.decode_face_64x64(raw_bytes)
                decoded_images.append(face)
                labels_list.append(cls_idx)

        if not decoded_images or not subject_ids:
            raise DatasetError(f"No supported face images found under {data_dir}.")

        images_arr = np.stack(decoded_images, axis=0).astype(np.float32, copy=False)
        labels_arr = np.asarray(labels_list, dtype=np.int64)
        return RawFaceDataset(
            dataset_source="directory",
            dataset_id=data_dir.name or "directory",
            images=images_arr,
            labels=labels_arr,
            subject_ids=tuple(subject_ids),
        )


def export_synthetic_face_directory(
    out_dir: Path,
    *,
    num_subjects: int = 16,
    images_per_subject: int = 10,
    seed: int = 42,
) -> Path:
    """Generate a deterministic directory of 64x64 synthetic grayscale face PNGs."""
    if num_subjects < 1 or images_per_subject < 1:
        raise ValidationError("num_subjects and images_per_subject must both be >= 1.")

    rng = np.random.default_rng(seed)
    out_dir.mkdir(parents=True, exist_ok=True)

    for subj_idx in range(num_subjects):
        subj_dir = out_dir / f"s{subj_idx:02d}"
        subj_dir.mkdir(parents=True, exist_ok=True)

        # Per-subject structural facial geometry & shading parameters
        bg_base = int(rng.integers(25, 75))
        skin_tone = int(rng.integers(145, 220))
        rx = float(rng.uniform(17.0, 23.0))
        ry = float(rng.uniform(21.0, 27.0))
        eye_dx = float(rng.uniform(6.5, 10.5))
        eye_y = float(rng.uniform(24.0, 29.0))
        eye_r = float(rng.uniform(2.0, 3.4))
        brow_offset = float(rng.uniform(4.0, 6.5))
        brow_tilt = float(rng.uniform(-2.2, 2.2))
        nose_len = float(rng.uniform(7.0, 12.0))
        mouth_w = float(rng.uniform(6.0, 11.0))
        mouth_curve = float(rng.uniform(-2.0, 3.0))
        hair_darkness = int(rng.integers(15, 70))
        hair_band = float(rng.uniform(4.0, 10.0))

        for img_idx in range(images_per_subject):
            shift_x = float(rng.uniform(-2.0, 2.0))
            shift_y = float(rng.uniform(-2.0, 2.0))
            contrast_delta = float(rng.uniform(-10.0, 10.0))

            canvas = Image.new("L", (FACE_WIDTH, FACE_HEIGHT), color=bg_base)
            draw = ImageDraw.Draw(canvas)

            # Subtle vertical background shading + hair cap
            cx = 32.0 + shift_x
            cy = 32.0 + shift_y
            draw.ellipse(
                (cx - rx - 1.0, cy - ry - hair_band * 0.4, cx + rx + 1.0, cy + 2.0),
                fill=hair_darkness,
            )

            # Face ellipse
            face_val = int(np.clip(skin_tone + contrast_delta, 80, 240))
            draw.ellipse(
                (cx - rx, cy - ry, cx + rx, cy + ry),
                fill=face_val,
                outline=max(20, face_val - 45),
            )

            # Eyes
            eye_fill = max(10, hair_darkness - 5)
            for side in (-1.0, 1.0):
                ex = cx + side * eye_dx
                ey = eye_y + shift_y
                draw.ellipse(
                    (ex - eye_r, ey - eye_r * 0.7, ex + eye_r, ey + eye_r * 0.7),
                    fill=235,
                    outline=eye_fill,
                )
                draw.ellipse(
                    (ex - eye_r * 0.45, ey - eye_r * 0.45, ex + eye_r * 0.45, ey + eye_r * 0.45),
                    fill=eye_fill,
                )
                # Eyebrows
                by = ey - brow_offset
                draw.line(
                    (
                        ex - eye_r * 1.1,
                        by - side * brow_tilt,
                        ex + eye_r * 1.1,
                        by + side * brow_tilt,
                    ),
                    fill=hair_darkness,
                    width=2,
                )

            # Nose bridge & tip
            ny_top = eye_y + shift_y + 2.0
            ny_bot = ny_top + nose_len
            nose_shade = max(30, face_val - 55)
            draw.line((cx, ny_top, cx, ny_bot), fill=nose_shade, width=2)
            draw.line((cx - 2.5, ny_bot, cx + 2.5, ny_bot), fill=nose_shade, width=1)

            # Mouth
            my = ny_bot + 5.5
            mouth_shade = max(25, face_val - 85)
            draw.line(
                (
                    cx - mouth_w,
                    my,
                    cx,
                    my + mouth_curve,
                    cx + mouth_w,
                    my,
                ),
                fill=mouth_shade,
                width=2,
            )

            arr = np.asarray(canvas, dtype=np.float32)
            noise = rng.normal(0.0, 4.5, size=(FACE_HEIGHT, FACE_WIDTH)).astype(np.float32)
            noisy = np.clip(arr + noise, 0.0, 255.0).round().astype(np.uint8)
            out_img = Image.fromarray(cast(NDArray[np.uint8], noisy), mode="L")
            out_img.save(subj_dir / f"img_{img_idx:02d}.png", format="PNG")

    return out_dir
