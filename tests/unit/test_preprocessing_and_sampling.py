"""Unit tests for zero-leakage preprocessing, Assignment 1 sampling, and image codec."""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pytest

from deep_neural_network.application.sampling import sample_assignment1_split
from deep_neural_network.domain.errors import (
    DatasetError,
    ProtocolSamplingError,
    ValidationError,
)
from deep_neural_network.domain.models import FeatureConfig, RawFaceDataset, SamplingConfig
from deep_neural_network.domain.preprocessing import FeaturePreprocessor, PreprocessorState
from deep_neural_network.infra.datasets import PillowImageCodec


def _make_uniquely_fingerprinted_dataset(
    *, num_subjects: int = 16, images_per_subject: int = 10
) -> RawFaceDataset:
    rng = np.random.default_rng(123)
    total = num_subjects * images_per_subject
    images = rng.uniform(0.05, 0.95, size=(total, 64, 64)).astype(np.float32)
    labels = np.repeat(np.arange(num_subjects, dtype=np.int64), images_per_subject)
    # Encode unique index in pixel (0, 0) & (0, 1) so any train/test overlap is detectable
    for idx in range(total):
        images[idx, 0, 0] = float(idx) / float(total + 1)
        images[idx, 0, 1] = float(idx % 17) / 17.0
    subject_ids = tuple(f"subj_{s:02d}" for s in range(num_subjects))
    return RawFaceDataset(
        dataset_source="directory",
        dataset_id="fingerprinted",
        images=images,
        labels=labels,
        subject_ids=subject_ids,
    )


@pytest.mark.parametrize(
    ("gallery_size", "probe_size"),
    [(10, 5), (12, 8), (15, 10)],
)
def test_assignment1_sampling_protocol_and_zero_overlap(
    gallery_size: int,
    probe_size: int,
) -> None:
    dataset = _make_uniquely_fingerprinted_dataset()
    cfg = SamplingConfig(seed=42, gallery_size=gallery_size, probe_size=probe_size, train_ratio=0.7)
    split = sample_assignment1_split(dataset, cfg)

    assert split.num_classes == gallery_size
    assert len(split.probe_class_indices) == probe_size
    assert set(split.probe_class_indices).issubset(set(range(gallery_size)))
    assert set(split.y_probe_test.tolist()) == set(split.probe_class_indices)
    assert set(split.y_gallery_test.tolist()) == set(range(gallery_size))

    train_hashes = {hashlib.sha256(img.tobytes()).hexdigest() for img in split.x_train}
    gallery_hashes = {hashlib.sha256(img.tobytes()).hexdigest() for img in split.x_gallery_test}
    probe_hashes = {hashlib.sha256(img.tobytes()).hexdigest() for img in split.x_probe_test}

    assert train_hashes.isdisjoint(gallery_hashes)
    assert train_hashes.isdisjoint(probe_hashes)
    assert probe_hashes.issubset(gallery_hashes)


def test_assignment1_sampling_is_deterministic_by_seed(
    synthetic_raw_dataset: RawFaceDataset,
) -> None:
    cfg_a = SamplingConfig(seed=99, gallery_size=12, probe_size=8)
    cfg_b = SamplingConfig(seed=99, gallery_size=12, probe_size=8)
    cfg_c = SamplingConfig(seed=100, gallery_size=12, probe_size=8)

    split_a = sample_assignment1_split(synthetic_raw_dataset, cfg_a)
    split_b = sample_assignment1_split(synthetic_raw_dataset, cfg_b)
    split_c = sample_assignment1_split(synthetic_raw_dataset, cfg_c)

    assert split_a.class_subject_ids == split_b.class_subject_ids
    assert split_a.probe_class_indices == split_b.probe_class_indices
    np.testing.assert_array_equal(split_a.x_train, split_b.x_train)
    np.testing.assert_array_equal(split_a.x_probe_test, split_b.x_probe_test)
    assert split_a.class_subject_ids != split_c.class_subject_ids


@pytest.mark.parametrize(
    ("kwargs"),
    [
        {"gallery_size": 9, "probe_size": 5},
        {"gallery_size": 16, "probe_size": 5},
        {"gallery_size": 12, "probe_size": 4},
        {"gallery_size": 12, "probe_size": 11},
        {"gallery_size": 10, "probe_size": 8, "train_ratio": 0.4},
    ],
)
def test_sampling_config_rejects_out_of_bounds_parameters(kwargs: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        SamplingConfig(**kwargs)  # type: ignore[arg-type]


def test_sampling_rejects_insufficient_subjects_or_images() -> None:
    small_ds = _make_uniquely_fingerprinted_dataset(num_subjects=8, images_per_subject=5)
    with pytest.raises(ProtocolSamplingError):
        sample_assignment1_split(small_ds, SamplingConfig(gallery_size=12, probe_size=8))

    single_img_ds = _make_uniquely_fingerprinted_dataset(num_subjects=12, images_per_subject=1)
    with pytest.raises(ProtocolSamplingError):
        sample_assignment1_split(single_img_ds, SamplingConfig(gallery_size=12, probe_size=8))


@pytest.mark.parametrize("feature_mode", ["pca", "raw_zscore"])
def test_preprocessor_zero_leakage_and_npz_roundtrip(
    synthetic_raw_dataset: RawFaceDataset,
    tmp_path: Path,
    feature_mode: str,
) -> None:
    split = sample_assignment1_split(synthetic_raw_dataset, SamplingConfig(seed=42))
    feat_cfg = FeatureConfig(
        feature_mode=feature_mode,  # type: ignore[arg-type]
        pca_components=32,
        whiten=True,
    )
    state = FeaturePreprocessor.fit(split.x_train, feat_cfg)
    expected_dim = 32 if feature_mode == "pca" else 4096
    assert state.output_dim == expected_dim

    x_probe_before = FeaturePreprocessor.transform(split.x_probe_test, state)
    assert x_probe_before.shape == (split.x_probe_test.shape[0], expected_dim)

    npz_path = tmp_path / f"prep_{feature_mode}.npz"
    np.savez_compressed(npz_path, allow_pickle=False, **state.to_arrays())
    with np.load(npz_path, allow_pickle=False) as loaded:
        restored = PreprocessorState.from_arrays(
            {k: loaded[k].astype(np.float64) for k in loaded.files}
        )

    x_probe_after = FeaturePreprocessor.transform(split.x_probe_test, restored)
    max_abs_diff = float(np.max(np.abs(x_probe_before - x_probe_after)))
    assert max_abs_diff < 1e-12


def test_pillow_image_codec_validation_and_preview_roundtrip(
    synthetic_dataset_dir: Path,
) -> None:
    codec = PillowImageCodec()
    with pytest.raises(DatasetError):
        codec.decode_face_64x64(b"")
    with pytest.raises(DatasetError):
        codec.decode_face_64x64(b"not-a-valid-image-stream")

    sample_png = next((synthetic_dataset_dir / "s00").glob("*.png"))
    face = codec.decode_face_64x64(sample_png.read_bytes())
    assert face.shape == (64, 64)
    assert face.dtype == np.float32
    assert float(np.min(face)) >= 0.0
    assert float(np.max(face)) <= 1.0

    b64 = codec.encode_preview_png_base64(face)
    assert b64 and "\n" not in b64
