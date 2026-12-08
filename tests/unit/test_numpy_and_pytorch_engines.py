"""Unit tests for NumPy backprop numerical gradients, engine convergence, and safe serialization."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from deep_neural_network.application.sampling import (
    compute_evaluation_metrics,
    sample_assignment1_split,
)
from deep_neural_network.domain.errors import ArtifactIntegrityError, ModelNotTrainedError
from deep_neural_network.domain.models import (
    ActivationKind,
    FeatureConfig,
    OptimizerKind,
    RawFaceDataset,
    SamplingConfig,
    TrainingConfig,
)
from deep_neural_network.domain.numpy_mlp_core import numerical_gradient_check
from deep_neural_network.domain.preprocessing import FeaturePreprocessor
from deep_neural_network.infra.engines.numpy_shallow import NumpyShallowEngine
from deep_neural_network.infra.engines.pytorch_shallow import PytorchShallowEngine


@pytest.mark.parametrize("activation", ["relu", "tanh", "sigmoid"])
@pytest.mark.parametrize("weight_decay", [0.0, 1e-2])
def test_numerical_gradient_check_below_1e_6(
    activation: ActivationKind,
    weight_decay: float,
) -> None:
    rel_errors = numerical_gradient_check(
        activation=activation,
        weight_decay=weight_decay,
        seed=42,
    )
    assert set(rel_errors.keys()) == {"W1", "b1", "W2", "b2"}
    for param_name, err in rel_errors.items():
        assert err < 1e-6, (
            f"Gradient check failed for {param_name} ({activation}, wd={weight_decay}): {err}"
        )


@pytest.mark.parametrize("optimizer", ["adam", "sgd_momentum"])
def test_numpy_and_pytorch_engines_converge_and_match_param_counts(
    synthetic_raw_dataset: RawFaceDataset,
    optimizer: OptimizerKind,
) -> None:
    split = sample_assignment1_split(
        synthetic_raw_dataset,
        SamplingConfig(seed=42, gallery_size=12, probe_size=8, train_ratio=0.7),
    )
    prep_state = FeaturePreprocessor.fit(
        split.x_train,
        FeatureConfig(feature_mode="pca", pca_components=32, whiten=True),
    )
    x_tr = FeaturePreprocessor.transform(split.x_train, prep_state)
    x_pr = FeaturePreprocessor.transform(split.x_probe_test, prep_state)
    x_ga = FeaturePreprocessor.transform(split.x_gallery_test, prep_state)

    lr = 0.01 if optimizer == "adam" else 0.05
    np_cfg = TrainingConfig(
        engine="numpy_mlp",
        hidden_dim=48,
        activation="relu",
        optimizer=optimizer,
        learning_rate=lr,
        weight_decay=1e-3,
        epochs=120,
        batch_size=16,
        seed=42,
        device="cpu",
    )
    pt_cfg = TrainingConfig(
        engine="pytorch_mlp",
        hidden_dim=48,
        activation="relu",
        optimizer=optimizer,
        learning_rate=lr,
        weight_decay=1e-3,
        epochs=120,
        batch_size=16,
        seed=42,
        device="cpu",
    )

    np_engine = NumpyShallowEngine()
    pt_engine = PytorchShallowEngine()

    np_out = np_engine.fit(x_tr, split.y_train, x_pr, split.y_probe_test, split.num_classes, np_cfg)
    pt_out = pt_engine.fit(x_tr, split.y_train, x_pr, split.y_probe_test, split.num_classes, pt_cfg)

    assert np_out.parameter_count == pt_out.parameter_count
    assert np_out.epoch_history[-1].train_loss < np_out.epoch_history[0].train_loss
    assert pt_out.epoch_history[-1].train_loss < pt_out.epoch_history[0].train_loss

    np_probe_proba = np_engine.predict_proba(x_pr)
    pt_probe_proba = pt_engine.predict_proba(x_pr)
    np.testing.assert_allclose(np.sum(np_probe_proba, axis=1), 1.0, atol=1e-5)
    np.testing.assert_allclose(np.sum(pt_probe_proba, axis=1), 1.0, atol=1e-5)

    np_metrics = compute_evaluation_metrics(
        y_probe_true=split.y_probe_test,
        probe_proba=np_probe_proba,
        y_gallery_true=split.y_gallery_test,
        gallery_proba=np_engine.predict_proba(x_ga),
        class_subject_ids=split.class_subject_ids,
        probe_class_indices=split.probe_class_indices,
    )
    pt_metrics = compute_evaluation_metrics(
        y_probe_true=split.y_probe_test,
        probe_proba=pt_probe_proba,
        y_gallery_true=split.y_gallery_test,
        gallery_proba=pt_engine.predict_proba(x_ga),
        class_subject_ids=split.class_subject_ids,
        probe_class_indices=split.probe_class_indices,
    )
    assert np_metrics.probe_accuracy >= 0.75
    assert pt_metrics.probe_accuracy >= 0.75


def test_engine_safe_serialization_and_tamper_rejection(
    synthetic_raw_dataset: RawFaceDataset,
    tmp_path: Path,
) -> None:
    untrained_np = NumpyShallowEngine()
    with pytest.raises(ModelNotTrainedError):
        untrained_np.predict_proba(np.zeros((1, 8), dtype=np.float64))
    with pytest.raises(ModelNotTrainedError):
        untrained_np.save_weights(tmp_path / "missing.npz")

    untrained_pt = PytorchShallowEngine()
    with pytest.raises(ModelNotTrainedError):
        untrained_pt.predict_proba(np.zeros((1, 8), dtype=np.float64))

    split = sample_assignment1_split(synthetic_raw_dataset, SamplingConfig(seed=42))
    prep = FeaturePreprocessor.fit(split.x_train, FeatureConfig(pca_components=24))
    x_tr = FeaturePreprocessor.transform(split.x_train, prep)
    x_pr = FeaturePreprocessor.transform(split.x_probe_test, prep)

    for engine_cls, fname in (
        (NumpyShallowEngine, "weights.npz"),
        (PytorchShallowEngine, "weights.pt"),
    ):
        cfg = TrainingConfig(
            engine="numpy_mlp" if engine_cls is NumpyShallowEngine else "pytorch_mlp",
            hidden_dim=16,
            epochs=20,
            device="cpu",
        )
        engine = engine_cls()
        engine.fit(x_tr, split.y_train, x_pr, split.y_probe_test, split.num_classes, cfg)
        expected = engine.predict_proba(x_pr)
        weights_file = tmp_path / fname
        engine.save_weights(weights_file)

        reloaded = engine_cls()
        reloaded.load_weights(
            weights_file,
            input_dim=prep.output_dim,
            num_classes=split.num_classes,
            config=cfg,
        )
        actual = reloaded.predict_proba(x_pr)
        np.testing.assert_allclose(expected, actual, atol=1e-6)

        bad_cfg = TrainingConfig(
            engine=cfg.engine,
            hidden_dim=cfg.hidden_dim + 4,
            epochs=20,
            device="cpu",
        )
        with pytest.raises(ArtifactIntegrityError):
            reloaded.load_weights(
                weights_file,
                input_dim=prep.output_dim,
                num_classes=split.num_classes,
                config=bad_cfg,
            )

        corrupt_file = tmp_path / f"corrupt_{fname}"
        corrupt_file.write_bytes(b"corrupted-binary-payload")
        with pytest.raises(ArtifactIntegrityError):
            reloaded.load_weights(
                corrupt_file,
                input_dim=prep.output_dim,
                num_classes=split.num_classes,
                config=cfg,
            )
