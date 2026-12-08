"""PyTorch engineering shallow MLP ClassifierEngine adapter."""

from __future__ import annotations

from pathlib import Path
import time
from typing import cast

import numpy as np
from numpy.typing import NDArray
import torch
from torch import nn

from deep_neural_network.domain.errors import (
    ArtifactIntegrityError,
    ModelNotTrainedError,
    ValidationError,
)
from deep_neural_network.domain.models import (
    ActivationKind,
    DevicePolicy,
    EpochMetric,
    TrainingConfig,
    TrainingOutput,
)


class _ShallowMlpModule(nn.Module):
    def __init__(
        self, input_dim: int, hidden_dim: int, num_classes: int, activation: ActivationKind
    ) -> None:
        super().__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.act: nn.Module
        if activation == "relu":
            self.act = nn.ReLU()
        elif activation == "tanh":
            self.act = nn.Tanh()
        else:
            self.act = nn.Sigmoid()
        self.fc2 = nn.Linear(hidden_dim, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return cast(torch.Tensor, self.fc2(self.act(self.fc1(x))))


def _resolve_device(policy: DevicePolicy) -> torch.device:
    if policy == "cpu":
        return torch.device("cpu")
    if policy == "cuda":
        if not torch.cuda.is_available():
            raise ValidationError("Requested device='cuda' but torch.cuda.is_available() is False.")
        return torch.device("cuda:0")
    return torch.device("cuda:0" if torch.cuda.is_available() else "cpu")


class PytorchShallowEngine:
    """Isomorphic PyTorch shallow MLP with weights_only=True safe serialization."""

    def __init__(self) -> None:
        self._model: _ShallowMlpModule | None = None
        self._device: torch.device = torch.device("cpu")

    @property
    def engine_name(self) -> str:
        return "pytorch_mlp"

    @property
    def weights_filename(self) -> str:
        return "weights.pt"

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
        device = _resolve_device(config.device)
        self._device = device
        torch.manual_seed(config.seed)

        n_samples, input_dim = x_train.shape
        model = _ShallowMlpModule(input_dim, config.hidden_dim, num_classes, config.activation)
        gen = torch.Generator().manual_seed(config.seed)
        if config.activation == "relu":
            nn.init.kaiming_normal_(model.fc1.weight, nonlinearity="relu", generator=gen)
        else:
            nn.init.xavier_normal_(model.fc1.weight, generator=gen)
        nn.init.zeros_(model.fc1.bias)
        nn.init.xavier_normal_(model.fc2.weight, generator=gen)
        nn.init.zeros_(model.fc2.bias)
        model.to(device)

        x_tr_t = torch.as_tensor(x_train, dtype=torch.float32, device=device)
        y_tr_t = torch.as_tensor(y_train, dtype=torch.long, device=device)
        x_ev_t = torch.as_tensor(x_eval, dtype=torch.float32, device=device)
        y_ev_t = torch.as_tensor(y_eval, dtype=torch.long, device=device)

        criterion = nn.CrossEntropyLoss()
        optimizer: torch.optim.Optimizer
        if config.optimizer == "adam":
            optimizer = torch.optim.Adam(
                model.parameters(),
                lr=config.learning_rate,
                weight_decay=config.weight_decay,
            )
        else:
            optimizer = torch.optim.SGD(
                model.parameters(),
                lr=config.learning_rate,
                momentum=0.9,
                weight_decay=config.weight_decay,
            )

        history: list[EpochMetric] = []
        for epoch_idx in range(1, config.epochs + 1):
            model.train()
            perm = torch.randperm(n_samples, generator=gen).to(device)
            for start in range(0, n_samples, config.batch_size):
                idx = perm[start : start + config.batch_size]
                optimizer.zero_grad()
                logits = model(x_tr_t[idx])
                loss = criterion(logits, y_tr_t[idx])
                loss.backward()
                optimizer.step()

            model.eval()
            with torch.no_grad():
                tr_logits = model(x_tr_t)
                tr_loss = float(criterion(tr_logits, y_tr_t).item())
                tr_acc = float((tr_logits.argmax(dim=1) == y_tr_t).float().mean().item())
                ev_logits = model(x_ev_t)
                ev_loss = float(criterion(ev_logits, y_ev_t).item())
                ev_acc = float((ev_logits.argmax(dim=1) == y_ev_t).float().mean().item())

            history.append(
                EpochMetric(
                    epoch=epoch_idx,
                    train_loss=tr_loss,
                    train_accuracy=tr_acc,
                    eval_loss=ev_loss,
                    eval_accuracy=ev_acc,
                )
            )

        self._model = model
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        param_count = sum(int(p.numel()) for p in model.parameters())
        return TrainingOutput(
            epoch_history=tuple(history),
            parameter_count=param_count,
            resolved_device=str(device),
            train_duration_ms=elapsed_ms,
        )

    def predict_proba(self, x: NDArray[np.float64]) -> NDArray[np.float64]:
        if self._model is None:
            raise ModelNotTrainedError("PytorchShallowEngine has not been trained or loaded.")
        self._model.eval()
        with torch.no_grad():
            x_t = torch.as_tensor(x, dtype=torch.float32, device=self._device)
            probs = torch.softmax(self._model(x_t), dim=1)
            return probs.cpu().numpy().astype(np.float64)

    def save_weights(self, path: Path) -> None:
        if self._model is None:
            raise ModelNotTrainedError("Cannot save PyTorch weights before training.")
        cpu_state = {k: v.detach().cpu() for k, v in self._model.state_dict().items()}
        torch.save(cpu_state, path)

    def load_weights(
        self,
        path: Path,
        *,
        input_dim: int,
        num_classes: int,
        config: TrainingConfig,
    ) -> None:
        model = _ShallowMlpModule(input_dim, config.hidden_dim, num_classes, config.activation)
        try:
            state_dict = torch.load(path, map_location="cpu", weights_only=True)
            model.load_state_dict(state_dict, strict=True)
        except Exception as exc:
            raise ArtifactIntegrityError(
                f"Failed to load PyTorch weights from {path}: {exc}"
            ) from exc
        self._device = torch.device("cpu")
        model.to(self._device)
        model.eval()
        self._model = model
