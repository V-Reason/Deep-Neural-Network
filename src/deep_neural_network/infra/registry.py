"""Unified task and engine registry hosting Phase 1 active and Phase 2 reserved slots."""

from __future__ import annotations

from collections.abc import Callable

from deep_neural_network.domain.errors import TaskNotActiveError, ValidationError
from deep_neural_network.domain.models import FACE_HEIGHT, FACE_WIDTH, TaskSpec
from deep_neural_network.domain.ports import ClassifierEngine
from deep_neural_network.infra.engines.numpy_shallow import NumpyShallowEngine
from deep_neural_network.infra.engines.pytorch_shallow import PytorchShallowEngine


class DefaultTaskEngineRegistry:
    """Explicit type-safe registry for Phase 1 shallow face net and Phase 2 deep vision slot."""

    def __init__(self) -> None:
        self._tasks: dict[str, TaskSpec] = {
            "assgts_1_shallow_face": TaskSpec(
                task_id="assgts_1_shallow_face",
                phase=1,
                title="Assignment 1: Shallow Face Recognition (NumPy vs PyTorch)",
                status="ACTIVE",
                input_channels=1,
                input_height=FACE_HEIGHT,
                input_width=FACE_WIDTH,
                supported_engines=("numpy_mlp", "pytorch_mlp"),
                description=(
                    "Random 10-15 subject gallery & 5-10 subject probe evaluation comparing "
                    "handcrafted NumPy backprop MLP against PyTorch engineering MLP."
                ),
            ),
            "assgts_2_deep_vision": TaskSpec(
                task_id="assgts_2_deep_vision",
                phase=2,
                title=(
                    "Assignment 2: Deep Network Image Recognition (Animals / Vehicles / Buildings)"
                ),
                status="PLANNED",
                input_channels=3,
                input_height=128,
                input_width=128,
                supported_engines=("pytorch_custom_cnn", "baseline_reference"),
                description=(
                    "Reserved Phase 2 extension slot for custom deep convolutional network "
                    "image recognition and baseline method benchmarking (>=20 samples)."
                ),
            ),
        }
        self._factories: dict[tuple[str, str], Callable[[], ClassifierEngine]] = {
            ("assgts_1_shallow_face", "numpy_mlp"): NumpyShallowEngine,
            ("assgts_1_shallow_face", "pytorch_mlp"): PytorchShallowEngine,
        }

    def list_tasks(self) -> tuple[TaskSpec, ...]:
        return tuple(self._tasks.values())

    def get_task(self, task_id: str) -> TaskSpec:
        if task_id not in self._tasks:
            raise ValidationError(f"Unknown task_id: '{task_id}'.")
        return self._tasks[task_id]

    def create_engine(self, task_id: str, engine_name: str) -> ClassifierEngine:
        spec = self.get_task(task_id)
        if spec.status != "ACTIVE":
            raise TaskNotActiveError(
                f"Task '{task_id}' (Phase {spec.phase}) is currently "
                f"'{spec.status}' and reserved for Phase 2."
            )
        key = (task_id, engine_name)
        if key not in self._factories:
            raise ValidationError(
                f"Unsupported engine '{engine_name}' for task '{task_id}'; "
                f"allowed: {spec.supported_engines}."
            )
        return self._factories[key]()
