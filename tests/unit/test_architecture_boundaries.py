"""AST architectural dependency audit and task registry slot tests."""

from __future__ import annotations

import ast
from pathlib import Path
import sys

import pytest

from deep_neural_network.domain.errors import TaskNotActiveError, ValidationError
from deep_neural_network.infra.registry import DefaultTaskEngineRegistry

SRC_ROOT = Path(__file__).resolve().parents[2] / "src" / "deep_neural_network"


def _iter_imported_modules(py_file: Path) -> list[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    modules: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.append(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            modules.append(node.module)
    return modules


def test_domain_has_only_stdlib_and_numpy_with_zero_side_effects() -> None:
    domain_dir = SRC_ROOT / "domain"
    forbidden_stdlib = {"sqlite3", "urllib", "http", "socket", "subprocess", "shutil", "io"}
    allowed_third_party = {"numpy"}

    for py_file in sorted(domain_dir.rglob("*.py")):
        for mod in _iter_imported_modules(py_file):
            top = mod.split(".")[0]
            if mod.startswith("deep_neural_network."):
                assert mod.startswith("deep_neural_network.domain"), (
                    f"{py_file.name} illegally imports non-domain module: {mod}"
                )
                continue
            assert top not in forbidden_stdlib, (
                f"{py_file.name} illegally imports side-effect stdlib module: {mod}"
            )
            if top not in sys.stdlib_module_names:
                assert top in allowed_third_party, (
                    f"{py_file.name} illegally imports external dependency: {mod}"
                )


def test_application_depends_only_on_stdlib_numpy_and_domain() -> None:
    app_dir = SRC_ROOT / "application"
    forbidden_stdlib = {"sqlite3", "urllib", "http", "socket", "subprocess"}
    allowed_third_party = {"numpy"}

    for py_file in sorted(app_dir.rglob("*.py")):
        for mod in _iter_imported_modules(py_file):
            top = mod.split(".")[0]
            if mod.startswith("deep_neural_network."):
                assert mod.startswith(
                    ("deep_neural_network.domain", "deep_neural_network.application")
                ), f"{py_file.name} violates inward dependency rule by importing {mod}"
                continue
            assert top not in forbidden_stdlib, (
                f"{py_file.name} illegally imports infra stdlib module: {mod}"
            )
            if top not in sys.stdlib_module_names:
                assert top in allowed_third_party, (
                    f"{py_file.name} illegally imports external dependency: {mod}"
                )


def test_infra_never_imports_interfaces_or_forbidden_packages() -> None:
    infra_dir = SRC_ROOT / "infra"
    forbidden_roots = {"cv2", "torchvision", "fastapi", "httpx", "sqlalchemy"}

    for py_file in sorted(infra_dir.rglob("*.py")):
        for mod in _iter_imported_modules(py_file):
            top = mod.split(".")[0]
            assert not mod.startswith("deep_neural_network.interfaces"), (
                f"{py_file.name} illegally imports interfaces: {mod}"
            )
            assert top not in forbidden_roots, (
                f"{py_file.name} illegally imports forbidden package: {mod}"
            )


def test_no_global_random_seed_calls_in_source() -> None:
    for py_file in sorted(SRC_ROOT.rglob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr == "seed" and isinstance(node.func.value, ast.Name):
                    assert node.func.value.id != "random", (
                        f"Global random.seed() forbidden in {py_file.name}"
                    )
                if (
                    node.func.attr == "seed"
                    and isinstance(node.func.value, ast.Attribute)
                    and node.func.value.attr == "random"
                ):
                    raise AssertionError(f"Global np.random.seed() forbidden in {py_file.name}")


def test_registry_exposes_phase1_active_and_phase2_planned_slots() -> None:
    registry = DefaultTaskEngineRegistry()
    tasks = {t.task_id: t for t in registry.list_tasks()}
    assert "assgts_1_shallow_face" in tasks
    assert "assgts_2_deep_vision" in tasks
    assert tasks["assgts_1_shallow_face"].status == "ACTIVE"
    assert tasks["assgts_2_deep_vision"].status == "PLANNED"

    with pytest.raises(TaskNotActiveError):
        registry.create_engine("assgts_2_deep_vision", "pytorch_custom_cnn")

    with pytest.raises(ValidationError):
        registry.create_engine("assgts_1_shallow_face", "nonexistent_engine")
