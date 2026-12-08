"""Handcrafted NumPy shallow MLP ClassifierEngine adapter."""

from __future__ import annotations

from pathlib import Path
import time

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.errors import ArtifactIntegrityError, ModelNotTrainedError
from deep_neural_network.domain.models import (
    ActivationKind,
    EpochMetric,
    TrainingConfig,
    TrainingOutput,
)
from deep_neural_network.domain.numpy_mlp_core import (
    AdamState,
    ParamDict,
    SgdMomentumState,
    compute_eval_loss_and_accuracy,
    compute_loss_and_gradients,
    forward_proba,
    init_mlp_parameters,
)


class NumpyShallowEngine:
    """Pure NumPy 2-layer MLP classifier with safe allow_pickle=False .npz persistence."""

    def __init__(self) -> None:
        self._params: ParamDict | None = None
        self._activation: ActivationKind = "relu"

    @property
    def engine_name(self) -> str:
        return "numpy_mlp"

    @property
    def weights_filename(self) -> str:
        return "weights.npz"

    def fit(
        self,
        x_train: NDArray[np.float64],
        y_train: NDArray[np.int64],
        x_eval: NDArray[np.float64],
        y_eval: NDArray[np.int64],
        num_classes: int,
        config: TrainingConfig,
    ) -> TrainingOutput:
        t0 = time.perf_counter()
        n_samples, input_dim = x_train.shape
        params = init_mlp_parameters(
            input_dim,
            config.hidden_dim,
            num_classes,
            activation=config.activation,
            seed=config.seed,
        )
        self._activation = config.activation
        rng = np.random.default_rng(config.seed)
        adam_opt = AdamState.create(params) if config.optimizer == "adam" else None
        sgd_opt = SgdMomentumState.create(params) if config.optimizer == "sgd_momentum" else None

        history: list[EpochMetric] = []
        for epoch_idx in range(1, config.epochs + 1):
            perm = rng.permutation(n_samples)
            for start in range(0, n_samples, config.batch_size):
                batch_idx = perm[start : start + config.batch_size]
                _, grads = compute_loss_and_gradients(
                    params,
                    x_train[batch_idx],
                    y_train[batch_idx],
                    activation=config.activation,
                    weight_decay=config.weight_decay,
                )
                if adam_opt is not None:
                    adam_opt.step(params, grads, lr=config.learning_rate)
                elif sgd_opt is not None:
                    sgd_opt.step(params, grads, lr=config.learning_rate)

            tr_loss, tr_acc = compute_eval_loss_and_accuracy(
                params,
                x_train,
                y_train,
                activation=config.activation,
                weight_decay=config.weight_decay,
            )
            ev_loss, ev_acc = compute_eval_loss_and_accuracy(
                params,
                x_eval,
                y_eval,
                activation=config.activation,
                weight_decay=config.weight_decay,
            )
            history.append(
                EpochMetric(
                    epoch=epoch_idx,
                    train_loss=tr_loss,
                    train_accuracy=tr_acc,
                    eval_loss=ev_loss,
                    eval_accuracy=ev_acc,
                )
            )

        self._params = params
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        param_count = sum(int(arr.size) for arr in params.values())
        return TrainingOutput(
            epoch_history=tuple(history),
            parameter_count=param_count,
            resolved_device="cpu",
            train_duration_ms=elapsed_ms,
        )

    def predict_proba(self, x: NDArray[np.float64]) -> NDArray[np.float64]:
        if self._params is None:
            raise ModelNotTrainedError("NumpyShallowEngine has not been trained or loaded.")
        return forward_proba(self._params, x, self._activation)

    def save_weights(self, path: Path) -> None:
        if self._params is None:
            raise ModelNotTrainedError("Cannot save weights before training.")
        np.savez_compressed(path, allow_pickle=False, **self._params)

    def load_weights(
        self,
        path: Path,
        *,
        input_dim: int,
        num_classes: int,
        config: TrainingConfig,
    ) -> None:
        try:
            with np.load(path, allow_pickle=False) as data:
                loaded = {key: data[key].astype(np.float64) for key in ("W1", "b1", "W2", "b2")}
        except Exception as exc:
            raise ArtifactIntegrityError(
                f"Failed to load NumPy weights from {path}: {exc}"
            ) from exc
        if loaded["W1"].shape != (input_dim, config.hidden_dim) or loaded["W2"].shape != (
            config.hidden_dim,
            num_classes,
        ):
            raise ArtifactIntegrityError("Loaded NumPy weight shapes do not match run metadata.")
        self._params = loaded
        self._activation = config.activation
