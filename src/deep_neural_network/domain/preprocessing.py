"""Zero-leakage Z-score standardization and sign-aligned SVD-PCA (Eigenfaces)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.errors import ValidationError
from deep_neural_network.domain.models import (
    FACE_FLAT_DIM,
    FACE_HEIGHT,
    FACE_WIDTH,
    FeatureConfig,
    FeatureMode,
)


def flatten_faces(images: NDArray[np.float32]) -> NDArray[np.float64]:
    """Validate (N, 64, 64) grayscale batch and flatten to float64 (N, 4096)."""
    if images.ndim == 2 and images.shape == (FACE_HEIGHT, FACE_WIDTH):
        images = images[np.newaxis, :, :]
    if images.ndim != 3 or images.shape[1:] != (FACE_HEIGHT, FACE_WIDTH):
        raise ValidationError(
            f"Expected face tensor (N, {FACE_HEIGHT}, {FACE_WIDTH}), got {images.shape}."
        )
    flat = images.reshape(images.shape[0], FACE_FLAT_DIM).astype(np.float64, copy=False)
    if not np.all(np.isfinite(flat)):
        raise ValidationError("Input face images contain NaN or Inf values.")
    return flat


@dataclass(frozen=True, slots=True)
class PreprocessorState:
    """Pure numeric state serializable to .npz with allow_pickle=False."""

    feature_mode: FeatureMode
    whiten: bool
    eps: float
    mean: NDArray[np.float64]  # (4096,)
    std: NDArray[np.float64]  # (4096,)
    components: NDArray[np.float64]  # (C, 4096) for pca else (0, 4096)
    scale: NDArray[np.float64]  # (C,) for pca else (0,)
    explained_variance_ratio: NDArray[np.float64]  # (C,) for pca else (0,)

    @property
    def output_dim(self) -> int:
        if self.feature_mode == "pca":
            return int(self.components.shape[0])
        return int(self.mean.shape[0])

    def to_arrays(self) -> dict[str, NDArray[np.float64]]:
        mode_code = 1.0 if self.feature_mode == "pca" else 0.0
        whiten_code = 1.0 if self.whiten else 0.0
        return {
            "meta": np.array([mode_code, whiten_code, self.eps], dtype=np.float64),
            "mean": self.mean,
            "std": self.std,
            "components": self.components,
            "scale": self.scale,
            "explained_variance_ratio": self.explained_variance_ratio,
        }

    @classmethod
    def from_arrays(cls, arrays: Mapping[str, NDArray[np.float64]]) -> PreprocessorState:
        required = {"meta", "mean", "std", "components", "scale", "explained_variance_ratio"}
        missing = required - set(arrays.keys())
        if missing:
            raise ValidationError(f"Corrupted preprocessor state, missing keys: {sorted(missing)}.")
        meta = arrays["meta"]
        if meta.shape != (3,):
            raise ValidationError("Invalid preprocessor meta vector shape.")
        feature_mode: FeatureMode = "pca" if float(meta[0]) >= 0.5 else "raw_zscore"
        whiten = bool(float(meta[1]) >= 0.5)
        eps = float(meta[2])
        return cls(
            feature_mode=feature_mode,
            whiten=whiten,
            eps=eps,
            mean=arrays["mean"].astype(np.float64),
            std=arrays["std"].astype(np.float64),
            components=arrays["components"].astype(np.float64),
            scale=arrays["scale"].astype(np.float64),
            explained_variance_ratio=arrays["explained_variance_ratio"].astype(np.float64),
        )


class FeaturePreprocessor:
    """Stateless fit/transform service guaranteeing zero test-to-train data leakage."""

    @staticmethod
    def fit(x_train_images: NDArray[np.float32], config: FeatureConfig) -> PreprocessorState:
        x_flat = flatten_faces(x_train_images)
        n_samples, n_features = x_flat.shape
        if n_samples < 3:
            raise ValidationError(
                f"Need at least 3 training samples to fit preprocessor, got {n_samples}."
            )

        mean = np.mean(x_flat, axis=0, dtype=np.float64)
        raw_std = np.std(x_flat, axis=0, dtype=np.float64)
        std = np.maximum(raw_std, config.eps)
        x_std = (x_flat - mean) / std

        if config.feature_mode == "raw_zscore":
            empty_comp = np.zeros((0, n_features), dtype=np.float64)
            empty_vec = np.zeros((0,), dtype=np.float64)
            return PreprocessorState(
                feature_mode="raw_zscore",
                whiten=config.whiten,
                eps=config.eps,
                mean=mean,
                std=std,
                components=empty_comp,
                scale=empty_vec,
                explained_variance_ratio=empty_vec,
            )

        # Truncated SVD on standardized training matrix with deterministic sign alignment
        _, singular_vals, vt = np.linalg.svd(x_std, full_matrices=False)
        max_abs_cols = np.argmax(np.abs(vt), axis=1)
        signs = np.sign(vt[np.arange(vt.shape[0]), max_abs_cols])
        signs[signs == 0.0] = 1.0
        vt_aligned = vt * signs[:, np.newaxis]

        effective_k = min(config.pca_components, n_samples - 1, n_features)
        if effective_k < 1:
            raise ValidationError("Effective PCA component count collapsed below 1.")

        components = vt_aligned[:effective_k].copy()
        dof = float(max(n_samples - 1, 1))
        all_variances = (singular_vals**2) / dof
        total_var = float(np.sum(all_variances))
        explained_var = all_variances[:effective_k]
        explained_ratio = (
            explained_var / total_var if total_var > config.eps else np.zeros_like(explained_var)
        )
        scale = (
            np.sqrt(explained_var + config.eps)
            if config.whiten
            else np.ones((effective_k,), dtype=np.float64)
        )
        return PreprocessorState(
            feature_mode="pca",
            whiten=config.whiten,
            eps=config.eps,
            mean=mean,
            std=std,
            components=components,
            scale=scale,
            explained_variance_ratio=explained_ratio,
        )

    @staticmethod
    def transform(x_images: NDArray[np.float32], state: PreprocessorState) -> NDArray[np.float64]:
        x_flat = flatten_faces(x_images)
        x_std = (x_flat - state.mean) / state.std
        if state.feature_mode == "raw_zscore":
            return x_std
        projected = x_std @ state.components.T
        return projected / state.scale
