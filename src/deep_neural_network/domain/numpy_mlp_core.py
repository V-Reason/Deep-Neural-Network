"""Pure hand-written NumPy shallow neural network math kernel (forward, backprop, optimizers)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.errors import ValidationError
from deep_neural_network.domain.models import ActivationKind

ParamDict = dict[str, NDArray[np.float64]]


def init_mlp_parameters(
    input_dim: int,
    hidden_dim: int,
    num_classes: int,
    *,
    activation: ActivationKind,
    seed: int,
) -> ParamDict:
    """Initialize 2-layer shallow MLP weights with He (ReLU) or Xavier (Tanh/Sigmoid) scaling."""
    if input_dim < 1 or hidden_dim < 1 or num_classes < 2:
        raise ValidationError("Invalid MLP dimensions.")
    rng = np.random.default_rng(seed)
    scale1 = (
        np.sqrt(2.0 / float(input_dim))
        if activation == "relu"
        else np.sqrt(2.0 / float(input_dim + hidden_dim))
    )
    scale2 = np.sqrt(2.0 / float(hidden_dim + num_classes))
    return {
        "W1": rng.normal(0.0, scale1, size=(input_dim, hidden_dim)).astype(np.float64),
        "b1": np.zeros((hidden_dim,), dtype=np.float64),
        "W2": rng.normal(0.0, scale2, size=(hidden_dim, num_classes)).astype(np.float64),
        "b2": np.zeros((num_classes,), dtype=np.float64),
    }


def apply_activation(z: NDArray[np.float64], kind: ActivationKind) -> NDArray[np.float64]:
    if kind == "relu":
        return np.maximum(0.0, z)
    if kind == "tanh":
        return np.tanh(z)
    if kind == "sigmoid":
        pos_mask = z >= 0.0
        out = np.empty_like(z, dtype=np.float64)
        out[pos_mask] = 1.0 / (1.0 + np.exp(-z[pos_mask]))
        exp_z = np.exp(z[~pos_mask])
        out[~pos_mask] = exp_z / (1.0 + exp_z)
        return out
    raise ValidationError(f"Unsupported activation: {kind}.")


def apply_activation_backward(
    z: NDArray[np.float64],
    activated: NDArray[np.float64],
    kind: ActivationKind,
) -> NDArray[np.float64]:
    if kind == "relu":
        return (z > 0.0).astype(np.float64)
    if kind == "tanh":
        return 1.0 - activated * activated
    if kind == "sigmoid":
        return activated * (1.0 - activated)
    raise ValidationError(f"Unsupported activation: {kind}.")


def stable_softmax_and_log_probs(
    logits: NDArray[np.float64],
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    exp_shifted = np.exp(shifted)
    sum_exp = np.sum(exp_shifted, axis=1, keepdims=True)
    probs = exp_shifted / sum_exp
    log_probs = shifted - np.log(sum_exp)
    return probs, log_probs


def forward_proba(
    params: ParamDict,
    x: NDArray[np.float64],
    activation: ActivationKind,
) -> NDArray[np.float64]:
    z1 = x @ params["W1"] + params["b1"]
    h1 = apply_activation(z1, activation)
    logits = h1 @ params["W2"] + params["b2"]
    probs, _ = stable_softmax_and_log_probs(logits)
    return probs


def compute_loss_and_gradients(
    params: ParamDict,
    x: NDArray[np.float64],
    y: NDArray[np.int64],
    *,
    activation: ActivationKind,
    weight_decay: float,
) -> tuple[float, ParamDict]:
    """Compute mean Cross-Entropy + 0.5 * weight_decay * ||W||_F^2 and analytical gradients."""
    n_samples = x.shape[0]
    if n_samples == 0:
        raise ValidationError("Batch size cannot be zero.")

    z1 = x @ params["W1"] + params["b1"]
    h1 = apply_activation(z1, activation)
    logits = h1 @ params["W2"] + params["b2"]
    probs, log_probs = stable_softmax_and_log_probs(logits)

    ce_loss = -float(np.mean(log_probs[np.arange(n_samples), y]))
    l2_loss = 0.5 * weight_decay * float(np.sum(params["W1"] ** 2) + np.sum(params["W2"] ** 2))
    total_loss = ce_loss + l2_loss

    dlogits = probs.copy()
    dlogits[np.arange(n_samples), y] -= 1.0
    dlogits /= float(n_samples)

    dw2 = h1.T @ dlogits + weight_decay * params["W2"]
    db2 = np.sum(dlogits, axis=0)
    dh1 = dlogits @ params["W2"].T
    dz1 = dh1 * apply_activation_backward(z1, h1, activation)
    dw1 = x.T @ dz1 + weight_decay * params["W1"]
    db1 = np.sum(dz1, axis=0)

    return total_loss, {"W1": dw1, "b1": db1, "W2": dw2, "b2": db2}


def compute_eval_loss_and_accuracy(
    params: ParamDict,
    x: NDArray[np.float64],
    y: NDArray[np.int64],
    *,
    activation: ActivationKind,
    weight_decay: float,
) -> tuple[float, float]:
    n_samples = x.shape[0]
    z1 = x @ params["W1"] + params["b1"]
    h1 = apply_activation(z1, activation)
    logits = h1 @ params["W2"] + params["b2"]
    probs, log_probs = stable_softmax_and_log_probs(logits)
    ce_loss = -float(np.mean(log_probs[np.arange(n_samples), y]))
    l2_loss = 0.5 * weight_decay * float(np.sum(params["W1"] ** 2) + np.sum(params["W2"] ** 2))
    preds = np.argmax(probs, axis=1)
    acc = float(np.mean(preds == y))
    return ce_loss + l2_loss, acc


def numerical_gradient_check(
    *,
    input_dim: int = 9,
    hidden_dim: int = 6,
    num_classes: int = 5,
    batch_size: int = 7,
    activation: ActivationKind = "relu",
    weight_decay: float = 1e-2,
    seed: int = 42,
    eps: float = 1e-6,
) -> dict[str, float]:
    """Return relative L2 error between analytical backprop and central finite differences."""
    rng = np.random.default_rng(seed)
    x = rng.normal(0.0, 1.0, size=(batch_size, input_dim)).astype(np.float64)
    y = rng.integers(0, num_classes, size=(batch_size,), dtype=np.int64)
    params = init_mlp_parameters(
        input_dim, hidden_dim, num_classes, activation=activation, seed=seed + 1
    )
    params["b1"] = rng.normal(0.0, 0.1, size=(hidden_dim,)).astype(np.float64)
    params["b2"] = rng.normal(0.0, 0.1, size=(num_classes,)).astype(np.float64)

    # Keep pre-activations strictly away from the non-differentiable ReLU kink z1 == 0
    if activation == "relu":
        z1 = x @ params["W1"] + params["b1"]
        too_close = np.min(np.abs(z1), axis=0) < 1e-3
        params["b1"] = params["b1"] + np.where(too_close, 0.05, 0.0)

    _, analytic_grads = compute_loss_and_gradients(
        params, x, y, activation=activation, weight_decay=weight_decay
    )
    rel_errors: dict[str, float] = {}
    for name in ("W1", "b1", "W2", "b2"):
        param_arr = params[name]
        numeric_grad = np.zeros_like(param_arr)
        flat_param = param_arr.reshape(-1)
        flat_num = numeric_grad.reshape(-1)
        for idx in range(flat_param.size):
            orig = float(flat_param[idx])
            flat_param[idx] = orig + eps
            loss_plus, _ = compute_loss_and_gradients(
                params, x, y, activation=activation, weight_decay=weight_decay
            )
            flat_param[idx] = orig - eps
            loss_minus, _ = compute_loss_and_gradients(
                params, x, y, activation=activation, weight_decay=weight_decay
            )
            flat_param[idx] = orig
            flat_num[idx] = (loss_plus - loss_minus) / (2.0 * eps)

        diff_norm = float(np.linalg.norm(analytic_grads[name] - numeric_grad))
        denom = max(
            float(np.linalg.norm(analytic_grads[name]) + np.linalg.norm(numeric_grad)),
            1e-12,
        )
        rel_errors[name] = diff_norm / denom
    return rel_errors


@dataclass
class SgdMomentumState:
    velocities: ParamDict

    @classmethod
    def create(cls, params: ParamDict) -> SgdMomentumState:
        return cls(velocities={k: np.zeros_like(v) for k, v in params.items()})

    def step(
        self,
        params: ParamDict,
        grads: ParamDict,
        *,
        lr: float,
        momentum: float = 0.9,
    ) -> None:
        for key in params:
            self.velocities[key] = momentum * self.velocities[key] - lr * grads[key]
            params[key] = params[key] + self.velocities[key]


@dataclass
class AdamState:
    m: ParamDict
    v: ParamDict
    step_count: int = 0

    @classmethod
    def create(cls, params: ParamDict) -> AdamState:
        return cls(
            m={k: np.zeros_like(v) for k, v in params.items()},
            v={k: np.zeros_like(v) for k, v in params.items()},
            step_count=0,
        )

    def step(
        self,
        params: ParamDict,
        grads: ParamDict,
        *,
        lr: float,
        beta1: float = 0.9,
        beta2: float = 0.999,
        eps: float = 1e-8,
    ) -> None:
        self.step_count += 1
        b1_corr = 1.0 - (beta1**self.step_count)
        b2_corr = 1.0 - (beta2**self.step_count)
        for key in params:
            g = grads[key]
            self.m[key] = beta1 * self.m[key] + (1.0 - beta1) * g
            self.v[key] = beta2 * self.v[key] + (1.0 - beta2) * (g * g)
            m_hat = self.m[key] / b1_corr
            v_hat = self.v[key] / b2_corr
            params[key] = params[key] - lr * m_hat / (np.sqrt(v_hat) + eps)
