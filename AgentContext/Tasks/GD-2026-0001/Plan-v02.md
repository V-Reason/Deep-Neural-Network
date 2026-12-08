# AI ENGINEERING TASK SPECIFICATION — GD-2026-0001 (Plan-v02)

## 0. Metadata
- Task ID: GD-2026-0001
- Plan Version: v02
- Status: APPROVED
- Workflow Version: v4.0
- Project Profile: core@4.0.0 + generic@4.0.0
- Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
- Task Level: L2
- Risk Level: R1
- Project / Engine / Platform: Deep-Neural-Network / Python 3.13.9 (uv 0.11.19) + SQLite 3.50.4 (builtin) / Windows 11 x86_64
- Branch / Base Commit: main / bb13acf407ee40428f1ccbd3c9db70273f0be1b5
- Planner: Gemini 4 Carbon + Agent 模式 + high 档位
- Worker: Gemini 4 Hydrogen + Agent 模式 + high 档位
- Watchdog: 独立 Antigravity 会话 + Gemini 4 Hydrogen + medium 档位
- Context: 00-ContextManifest.md (commit bb13acf407ee40428f1ccbd3c9db70273f0be1b5)
- Computer-Use Authorization: NONE
- Execution Attempt Cap: A01-A03
- Created At: 2026-12-08 11:51 (UTC+8)

## 1. Objective
作为项目 **Phase 1 全栈计划的首棒里程碑（Phase 1A：统一核心底座 + 作业 1 双引擎算法 + SQLite 训评入库与 CLI 闭环）**，在 `Deep-Neural-Network` 仓库中依据本计划 **第 5.4 节由 Planner（Gemini 4 Carbon）锁定的核心框架与双引擎算法基准代码**，由 Worker 完成外围基础设施适配器、CLI 接线、工程配置修缮与全量自动化测试验证：

1. **核心代码落地与隔离环境装配**：在 `uv` 管理的独立 `.venv`（Python 3.13.9）中落地第 5.4 节给出的 8 个核心模块（`domain/{errors,models,ports,preprocessing,numpy_mlp_core}.py`、`application/{sampling,experiment_service}.py`、`infra/engines/{numpy_shallow,pytorch_shallow}.py`、`infra/registry.py`），装配 `ruff`、`mypy`、`pytest` 与 `dnn` CLI，并将实测通过的门禁命令登记至 `AgentContext/BuildAndTest.md`。
2. **统一核心框架与 Phase 2 扩展槽**：保持 `interfaces -> application -> domain` 与 `infra -> application/domain` 单向依赖；在注册表与 SQLite 中同时维护激活态 `assgts_1_shallow_face` 与预留态 `assgts_2_deep_vision`（Phase 2 作业 2 深层图像识别扩展槽）。
3. **作业 1 标准/离线双模数据与可复现抽样**：围绕核心端口补齐 `infra/datasets.py`，默认支持 AT&T Olivetti Faces 标准人脸库（带 `data/cache/olivetti_faces.npz` 本地缓存）与 `directory` 本地目录离线模式（含 `export-offline-sample` 确定性合成人脸导出），严格执行“随机选 10–15 人建样本库、随机选 5–10 人留出测试”协议。
4. **NumPy 纯手写浅层网络 vs PyTorch 工程版同基准对照**：基于第 5.4 节锁定的数学内核（无泄漏 Z-score + 确定性符号对齐 SVD-PCA、解析反向传播 + 有限差分数值梯度误差 `< 1e-6`、`sgd_momentum`/`adam`、`.npz` `allow_pickle=False` 与 `.pt` `weights_only=True`），实现配对对比训评。
5. **SQLite 入库、单图推理与门禁全绿**：补齐 `infra/sqlite_repo.py`、`infra/artifact_store.py`、`application/inference_service.py` 与 `interfaces/{container,cli}.py`，使 `uv run dnn compare` 与 `uv run dnn infer` 端到端跑通并持久化至 `data/experiments.sqlite3`，为 `GD-2026-0002`（FastAPI）与 `GD-2026-0003`（React/Vite）提供零返工底座。

## 2. Non-goals
- **本单（GD-2026-0001 / Phase 1A）不实装 FastAPI HTTP 路由**：Web API（`/api/v1/*`）属后续子任务 `GD-2026-0002`（Phase 1B），本单严禁写入 `src/deep_neural_network/interfaces/api/**`，不引入 `fastapi` / `python-multipart` / `httpx`。
- **本单不实装 React/Vite 前端工程**：前端展示台属后续子任务 `GD-2026-0003`（Phase 1C），本单严禁创建 `frontend/**`。
- **不实装 Phase 2（作业 2 深层网络图像识别）卷积模型与训练业务代码**：仅落地 `assgts_2_deep_vision` 注册契约与通用 SQLite 表结构。
- **不擅自重写或篡改第 5.4 节核心算法方程与领域契约**：Worker 职责为围绕核心代码做外围适配、类型/格式修缮与测试验证，不得更改反向传播公式、SVD-PCA 无泄漏边界或抽样不变量。
- **不引入 `opencv-python`（`cv2`）或 `torchvision`**，不做前端在线训练、异步任务队列、同学照片采集、视频录制或报告排版；未经 CEO 明确授权不执行 `git commit / merge / push / tag / reset`。

## 3. Current State
- **VERIFIED**（Git 与工作流基线）：分支 `main`，HEAD `bb13acf407ee40428f1ccbd3c9db70273f0be1b5`，`python scripts/workflow-cli.py doctor .` 返回 `✓ doctor OK`（退出码 0）；`00-ContextManifest.md` 锁定同一 Base Commit 与 Profile Hash `sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86`。
- **VERIFIED**（暂存上下文原路径映射）：`FeedDrop/` 含 8 份新仓种子态文件：`L1-ProjectOverview.md` -> `AgentContext/ProjectOverview.md`、`L1-CodingStandards.md` -> `AgentContext/CodingStandards.md`、`L1-BuildAndTest.md` -> `AgentContext/BuildAndTest.md`（仅含 `doctor` 命令，待装配后登记真实门禁）、`L2-ProjectBoard.md` -> `AgentContext/ProjectBoard.md`、`L2-Architecture.md` -> `AgentContext/Architecture.md`、`L2-ModuleMap.md` -> `AgentContext/ModuleMap.md`、`L2-Dependencies.md` -> `AgentContext/Dependencies.md`、`L3-git-recent-context.txt` -> `git:recent`（业务源码为 0）。
- **VERIFIED**（版本升版说明）：`Plan-v01.md` 已保留为历史草案版本；应 CEO 要求，本版 `Plan-v02.md` 在第 5.4–5.5 节补充了完整的框架与双引擎核心基准代码及 Worker 修缮边界，其余任务拆分与范围不变。
- **VERIFIED**（核心数学内核实测验算）：Planner 已在本机 `Python 3.13.9` + `numpy 2.4.2` 内存沙箱实测第 5.4 节的确定性符号翻转 SVD-PCA 与浅层 MLP 解析反向传播梯度，`relu` / `tanh` / `sigmoid` 三种激活下与中心有限差分数值梯度的相对误差均在 `1.87e-10` 至 `2.01e-09` 之间（远优于 `< 1e-6` 门禁阈值）。
- **VERIFIED**（未跟踪策略文件与 `.gitignore` 现状）：工作区存在 CEO 预置未跟踪文件 `AgentContext/RoleModelPolicy.md`（SHA-256 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`），列入形式 `CREATE` 边界以兼容 `validate --for watchdog`，并由 `AC-01` 哈希锁定零改动；`.gitignore` 须在 `# END AGENT_WORKFLOW_KIT:core:core` 之后追加 `.venv/`、`data/` 等忽略规则。
- **VERIFIED**（作业需求与运行时）：本机唯一已装解释器为 `Python 3.13.9`（`T:\Python\python.exe`），`uv 0.11.19`；包名由 `WorkflowProfile.toml` 锁定为 `deep_neural_network`；`docs/assignments/assgts_1.md` 与 `assgts_2.md` 要求已核实。
- **OBSERVED**（GPU 环境）：据 `TaskBrief.md` 记录，本机含 RTX 4060 Laptop GPU（Driver 610.74），无 `nvcc`。
- **INFERRED**（Figshare 网络波动）：首次在线拉取 Olivetti 可能受外网波动影响；通过 `data/cache/olivetti_faces.npz` 缓存、`--npz-path` 本地导入与 `--dataset-source directory` 离线模式兜底，`pytest` 全程零外网依赖。

## 4. Constraints
- **语言与依赖硬约束**：`requires-python = ">=3.12,<3.14"`，使用 `uv` 在 `.venv` 绑定本机 `Python 3.13.9`，禁止全局 `pip install`。运行时依赖仅限 `numpy>=2.1,<3.0`、`pillow>=11.0,<13.0`、`scikit-learn>=1.6,<2.0`、`torch>=2.6,<3.0`；开发依赖仅限 `pytest>=8.3,<10.0`、`ruff>=0.9,<1.0`、`mypy>=1.14,<2.0`。
- **分层单向依赖硬约束**：
  - `domain/`：仅允许 Python 标准库与 `numpy`，零文件、数据库、网络、`torch`、`PIL`、`sklearn` 副作用。
  - `application/`：仅允许 Python 标准库与 `domain/`，严禁导入 `infra/` 或 `interfaces/`。
  - `infra/`：实现 `domain.ports` 定义的 `Protocol`。
  - `interfaces/`：唯一组合根（`container.py`）与 CLI（`cli.py`）。
- **核心代码保真硬约束**：Worker 必须以第 5.4 节核心代码为基准落盘，仅允许补充 `__init__.py` 导出、完善类型注解或修复静态检查细节，**禁止删减契约字段、改动梯度/PCA 数学公式或放宽参数校验**。
- **安全与资源释放硬约束**：`np.load` 必须 `allow_pickle=False`；`torch.load` 必须 `weights_only=True`；SQLite 连接必须使用 `contextlib.closing` 确保句柄即时关闭并开启 `WAL` 与 `foreign_keys=ON`；`pyproject.toml` 工具配置必须显式排除 `AgentContext` 与 `scripts`。

## 5. Proposed Design

### 5.1 Phase 1 三棒拓扑拆分方案
| 拓扑顺序 | Task ID | 里程碑定位 | 前置依赖 | 独占写入主目录 |
| --- | --- | --- | --- | --- |
| **第 1 棒（当前单）** | `GD-2026-0001` | **Phase 1A**：核心框架 + 作业 1 双引擎算法 + SQLite 入库 + CLI | `bb13acf` | `pyproject.toml`、`src/deep_neural_network/{domain,application,infra}`、`interfaces/{container,cli}.py`、`tests/**` |
| **第 2 棒（后续单）** | `GD-2026-0002` | **Phase 1B**：FastAPI 只读看板与实时单图推理后端（`/api/v1/*`） | `GD-2026-0001` | `src/deep_neural_network/interfaces/api/**`、`tests/integration/test_fastapi_api.py` |
| **第 3 棒（后续单）** | `GD-2026-0003` | **Phase 1C**：React + TypeScript + Vite 作品集展示与实时推理前端 | `GD-2026-0002` | `frontend/**`、`README.md`（托管块外） |

### 5.2 关键技术选型决策摘要
| 决策项 | 锁定推荐方案 | 备选方案与淘汰理由 |
| --- | --- | --- |
| 运行时与图像栈 | 本机 `Python 3.13.9` + PyPI `torch`（内置 `device="auto"`）+ `Pillow`/`NumPy`（零 OpenCV） | 淘汰降级 Python 3.12（需额外联网拉解释器）；淘汰 `opencv-python`（C++ 体积重且与 `Pillow` 重复）；2.8GB CUDA Wheel 延后至 Phase 2 按需切换 |
| 默认公开人脸库 | AT&T Olivetti Faces（40 人 × 10 张 `64×64`）+ `directory` 本地离线目录双模 | 淘汰 LFW 作默认主库（>200MB 易超时且类别极不均衡，掩盖浅层 MLP 教学对比特征）；用户仍可导出为 `directory` 接入 |
| 特征与浅层拓扑 | 训练集无泄漏 Z-score + 确定性符号翻转 SVD-PCA（默认 48 维，可切 `raw_zscore`）+ 单隐层 MLP | 纯 NumPy 数组字典持久化（`allow_pickle=False`），彻底消除 `sklearn` Pickle 反序列化安全风险 |

### 5.3 目标目录结构（GD-2026-0001 落地范围）
```text
src/deep_neural_network/
  __init__.py
  domain/
    __init__.py
    errors.py              # [5.4.1 Planner 锁定核心] 领域异常体系
    models.py              # [5.4.2 Planner 锁定核心] 领域不可变数据契约（含 Phase 2 槽位）
    ports.py               # [5.4.3 Planner 锁定核心] 六大 Protocol 抽象端口
    preprocessing.py       # [5.4.4 Planner 锁定核心] 无泄漏 Z-score + 符号对齐 SVD-PCA
    numpy_mlp_core.py      # [5.4.5 Planner 锁定核心] 手写前向/解析反向传播/有限差分校验/Adam&SGD
  application/
    __init__.py
    sampling.py            # [5.4.6 Planner 锁定核心] 作业 1 (10-15 / 5-10) 可复现抽样与指标计算
    experiment_service.py  # [5.4.7 Planner 锁定核心] 单模型训评与双引擎同基准配对对比编排
    inference_service.py   # [5.5 Worker 修缮补齐] SHA-256 校验 + 单图预处理预览 + Top-K 推理服务
  infra/
    __init__.py
    registry.py            # [5.4.8 Planner 锁定核心] 任务与引擎注册表（Phase 1 激活 + Phase 2 预留）
    engines/
      __init__.py
      numpy_shallow.py     # [5.4.8 Planner 锁定核心] NumPy 浅层引擎适配器（.npz allow_pickle=False）
      pytorch_shallow.py   # [5.4.8 Planner 锁定核心] PyTorch 同构浅层引擎适配器（.pt weights_only=True）
    datasets.py            # [5.5 Worker 修缮补齐] Olivetti 缓存加载 + 本地目录加载 + Pillow 编解码 + 离线合成人脸导出
    artifact_store.py      # [5.5 Worker 修缮补齐] 产物目录原子保存与聚合 SHA-256 校验
    sqlite_repo.py         # [5.5 Worker 修缮补齐] 标准库 sqlite3 WAL 仓储（tasks + experiment_runs）
  interfaces/
    __init__.py
    container.py           # [5.5 Worker 修缮补齐] 唯一依赖注入组合根
    cli.py                 # [5.5 Worker 修缮补齐] `dnn` CLI（tasks/export-offline-sample/train/compare/runs/show-run/infer）
```

### 5.4 核心框架与双引擎算法基准代码（Planner 锁定核心实现）

> 以下 8 组核心代码已由 Planner 严格按 Python 3.13 类型规范与数学不变量设计完毕。Worker 施工时须将其原样落盘为对应模块骨架，再围绕其编写第 5.5 节外围适配器、CLI 与测试。

#### 5.4.1 `src/deep_neural_network/domain/errors.py`
```python
"""Domain exception hierarchy with zero external dependencies."""

from __future__ import annotations


class DomainError(Exception):
    """Base error for all domain and application rule violations."""


class ValidationError(DomainError):
    """Raised when configuration parameters or inputs violate invariants."""


class DatasetError(DomainError):
    """Raised when dataset loading, decoding, or caching fails."""


class ProtocolSamplingError(DomainError):
    """Raised when dataset subjects/images cannot satisfy the sampling protocol."""


class ModelNotTrainedError(DomainError):
    """Raised when inference or serialization is requested before fitting."""


class ArtifactIntegrityError(DomainError):
    """Raised when persisted model/preprocessor artifacts fail SHA-256 or schema checks."""


class TaskNotActiveError(DomainError):
    """Raised when attempting to instantiate an engine for a reserved future-phase task."""
```

#### 5.4.2 `src/deep_neural_network/domain/models.py`
```python
"""Immutable domain entities and value objects shared across Phase 1 and Phase 2."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.errors import ValidationError

ActivationKind = Literal["relu", "tanh", "sigmoid"]
OptimizerKind = Literal["adam", "sgd_momentum"]
FeatureMode = Literal["pca", "raw_zscore"]
DatasetSource = Literal["olivetti", "directory"]
DevicePolicy = Literal["auto", "cpu", "cuda"]
TaskStatus = Literal["ACTIVE", "PLANNED"]

FACE_HEIGHT = 64
FACE_WIDTH = 64
FACE_FLAT_DIM = FACE_HEIGHT * FACE_WIDTH


@dataclass(frozen=True, slots=True)
class TaskSpec:
    """Metadata descriptor for an assignment task slot (Phase 1 active or Phase 2 planned)."""

    task_id: str
    phase: int
    title: str
    status: TaskStatus
    input_channels: int
    input_height: int
    input_width: int
    supported_engines: tuple[str, ...]
    description: str


@dataclass(frozen=True, slots=True)
class RawFaceDataset:
    """Normalized grayscale 64x64 face dataset in [0.0, 1.0]."""

    dataset_source: DatasetSource
    dataset_id: str
    images: NDArray[np.float32]  # shape: (N, 64, 64), float32 in [0, 1]
    labels: NDArray[np.int64]  # shape: (N,), values in 0..num_total_subjects-1
    subject_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.images.ndim != 3 or self.images.shape[1:] != (FACE_HEIGHT, FACE_WIDTH):
            raise ValidationError(
                f"Expected images shape (N, {FACE_HEIGHT}, {FACE_WIDTH}), got {self.images.shape}."
            )
        if self.labels.ndim != 1 or self.labels.shape[0] != self.images.shape[0]:
            raise ValidationError("Dataset labels length must match images count.")
        if len(self.subject_ids) == 0:
            raise ValidationError("Dataset subject_ids cannot be empty.")


@dataclass(frozen=True, slots=True)
class SamplingConfig:
    """Assignment 1 random gallery (10-15 subjects) and probe (5-10 subjects) protocol."""

    seed: int = 42
    gallery_size: int = 12
    probe_size: int = 8
    train_ratio: float = 0.7

    def __post_init__(self) -> None:
        if not (10 <= self.gallery_size <= 15):
            raise ValidationError(
                f"Assignment 1 requires gallery_size in [10, 15], got {self.gallery_size}."
            )
        if not (5 <= self.probe_size <= min(10, self.gallery_size)):
            raise ValidationError(
                f"Assignment 1 requires probe_size in [5, min(10, gallery_size)], got {self.probe_size}."
            )
        if not (0.5 <= self.train_ratio <= 0.85):
            raise ValidationError(
                f"train_ratio must be in [0.5, 0.85] to preserve train/test split, got {self.train_ratio}."
            )


@dataclass(frozen=True, slots=True)
class SampledSplit:
    """Zero-leakage stratified split produced by the Assignment 1 sampling engine."""

    class_subject_ids: tuple[str, ...]  # length K = gallery_size (local class 0..K-1)
    probe_class_indices: tuple[int, ...]  # length M = probe_size (subset of 0..K-1)
    x_train: NDArray[np.float32]  # (N_train, 64, 64)
    y_train: NDArray[np.int64]  # (N_train,) in 0..K-1
    x_gallery_test: NDArray[np.float32]  # (N_gallery_test, 64, 64) held-out across all K classes
    y_gallery_test: NDArray[np.int64]  # (N_gallery_test,) in 0..K-1
    x_probe_test: NDArray[np.float32]  # (N_probe_test, 64, 64) held-out for M probe subjects only
    y_probe_test: NDArray[np.int64]  # (N_probe_test,) in 0..K-1

    @property
    def num_classes(self) -> int:
        return len(self.class_subject_ids)

    @property
    def probe_subject_ids(self) -> tuple[str, ...]:
        return tuple(self.class_subject_ids[idx] for idx in self.probe_class_indices)


@dataclass(frozen=True, slots=True)
class FeatureConfig:
    """Feature extraction configuration fitted strictly on training images."""

    feature_mode: FeatureMode = "pca"
    pca_components: int = 48
    whiten: bool = True
    eps: float = 1e-6

    def __post_init__(self) -> None:
        if self.feature_mode not in ("pca", "raw_zscore"):
            raise ValidationError(f"Unsupported feature_mode: {self.feature_mode}.")
        if self.pca_components < 2:
            raise ValidationError(f"pca_components must be >= 2, got {self.pca_components}.")
        if self.eps <= 0.0:
            raise ValidationError("eps must be positive.")


@dataclass(frozen=True, slots=True)
class TrainingConfig:
    """Hyperparameters shared identically across NumPy and PyTorch shallow MLP engines."""

    engine: str = "numpy_mlp"
    hidden_dim: int = 64
    activation: ActivationKind = "relu"
    optimizer: OptimizerKind = "adam"
    learning_rate: float = 0.01
    weight_decay: float = 1e-3
    epochs: int = 250
    batch_size: int = 16
    seed: int = 42
    device: DevicePolicy = "auto"

    def __post_init__(self) -> None:
        if self.hidden_dim < 4:
            raise ValidationError(f"hidden_dim must be >= 4, got {self.hidden_dim}.")
        if self.activation not in ("relu", "tanh", "sigmoid"):
            raise ValidationError(f"Unsupported activation: {self.activation}.")
        if self.optimizer not in ("adam", "sgd_momentum"):
            raise ValidationError(f"Unsupported optimizer: {self.optimizer}.")
        if self.learning_rate <= 0.0:
            raise ValidationError("learning_rate must be > 0.")
        if self.weight_decay < 0.0:
            raise ValidationError("weight_decay must be >= 0.")
        if self.epochs < 1:
            raise ValidationError("epochs must be >= 1.")
        if self.batch_size < 1:
            raise ValidationError("batch_size must be >= 1.")


@dataclass(frozen=True, slots=True)
class EpochMetric:
    epoch: int
    train_loss: float
    train_accuracy: float
    eval_loss: float
    eval_accuracy: float


@dataclass(frozen=True, slots=True)
class SubjectMetric:
    class_index: int
    subject_id: str
    is_probe: bool
    precision: float
    recall: float
    f1: float
    support: int


@dataclass(frozen=True, slots=True)
class EvaluationMetrics:
    probe_accuracy: float
    probe_top3_accuracy: float
    full_gallery_accuracy: float
    macro_f1: float
    confusion_matrix: tuple[tuple[int, ...], ...]  # K x K matrix on probe set against all K classes
    per_subject_metrics: tuple[SubjectMetric, ...]


@dataclass(frozen=True, slots=True)
class TrainingOutput:
    epoch_history: tuple[EpochMetric, ...]
    parameter_count: int
    resolved_device: str
    train_duration_ms: float


@dataclass(frozen=True, slots=True)
class ExperimentRunRecord:
    """Complete persisted experiment run record (Phase 1 & Phase 2 compatible)."""

    run_id: str
    task_id: str
    comparison_group_id: str | None
    engine: str
    dataset_source: str
    dataset_id: str
    seed: int
    status: str
    device: str
    primary_metric_name: str
    primary_accuracy: float
    full_gallery_accuracy: float | None
    macro_f1: float
    train_duration_ms: float
    infer_latency_ms: float
    parameter_count: int
    config_json: str
    protocol_json: str
    metrics_json: str
    artifact_dir: str
    artifact_sha256: str
    created_at: str


@dataclass(frozen=True, slots=True)
class PredictionItem:
    rank: int
    class_index: int
    subject_id: str
    confidence: float


@dataclass(frozen=True, slots=True)
class InferenceOutput:
    run_id: str
    task_id: str
    engine: str
    predicted_class_index: int
    predicted_subject_id: str
    confidence: float
    latency_ms: float
    top_k: tuple[PredictionItem, ...]
    preprocessed_preview_png_base64: str
```

#### 5.4.3 `src/deep_neural_network/domain/ports.py`
```python
"""Abstract Protocol ports inverting dependencies between application and infra."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.models import (
    DatasetSource,
    ExperimentRunRecord,
    RawFaceDataset,
    TaskSpec,
    TrainingConfig,
    TrainingOutput,
)


class DatasetProvider(Protocol):
    """Loads standard Olivetti or offline local directory face datasets."""

    def load(
        self,
        source: DatasetSource,
        *,
        data_dir: Path | None = None,
        npz_path: Path | None = None,
    ) -> RawFaceDataset: ...


class ImageCodec(Protocol):
    """Decodes raw image bytes to 64x64 grayscale [0,1] arrays and encodes PNG previews."""

    def decode_face_64x64(self, raw_bytes: bytes) -> NDArray[np.float32]: ...

    def encode_preview_png_base64(self, face_64x64: NDArray[np.float32]) -> str: ...


class ClassifierEngine(Protocol):
    """Unified training, probability prediction, and safe weight persistence contract."""

    @property
    def engine_name(self) -> str: ...

    @property
    def weights_filename(self) -> str: ...

    def fit(
        self,
        x_train: NDArray[np.float64],
        y_train: NDArray[np.int64],
        x_eval: NDArray[np.float64],
        y_eval: NDArray[np.int64],
        num_classes: int,
        config: TrainingConfig,
    ) -> TrainingOutput: ...

    def predict_proba(self, x: NDArray[np.float64]) -> NDArray[np.float64]: ...

    def save_weights(self, path: Path) -> None: ...

    def load_weights(
        self,
        path: Path,
        *,
        input_dim: int,
        num_classes: int,
        config: TrainingConfig,
    ) -> None: ...


class TaskEngineRegistry(Protocol):
    """Registry of active Phase 1 and planned Phase 2 tasks and classifier engines."""

    def list_tasks(self) -> tuple[TaskSpec, ...]: ...

    def get_task(self, task_id: str) -> TaskSpec: ...

    def create_engine(self, task_id: str, engine_name: str) -> ClassifierEngine: ...


class ArtifactStore(Protocol):
    """Filesystem artifact manager with SHA-256 integrity verification."""

    def save_run_artifacts(
        self,
        run_id: str,
        *,
        engine: ClassifierEngine,
        preprocessor_arrays: Mapping[str, NDArray[np.float64]],
        metadata: Mapping[str, object],
    ) -> tuple[str, str]: ...

    def load_run_artifacts(
        self,
        artifact_dir: str,
        *,
        expected_sha256: str,
    ) -> tuple[Path, dict[str, NDArray[np.float64]], dict[str, object]]: ...


class ExperimentRepository(Protocol):
    """Persistent SQLite storage port for tasks and experiment run records."""

    def sync_tasks(self, tasks: tuple[TaskSpec, ...]) -> None: ...

    def save_run(self, record: ExperimentRunRecord) -> None: ...

    def get_run(self, run_id: str) -> ExperimentRunRecord | None: ...

    def list_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        limit: int = 50,
    ) -> tuple[ExperimentRunRecord, ...]: ...
```

#### 5.4.4 `src/deep_neural_network/domain/preprocessing.py`
```python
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
            raise ValidationError(f"Need at least 3 training samples to fit preprocessor, got {n_samples}.")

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
```

#### 5.4.5 `src/deep_neural_network/domain/numpy_mlp_core.py`
```python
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
    """Compute exact mean Cross-Entropy + 0.5 * weight_decay * ||W||_F^2 and analytical gradients."""
    n_samples = x.shape[0]
    if n_samples == 0:
        raise ValidationError("Batch size cannot be zero.")

    z1 = x @ params["W1"] + params["b1"]
    h1 = apply_activation(z1, activation)
    logits = h1 @ params["W2"] + params["b2"]
    probs, log_probs = stable_softmax_and_log_probs(logits)

    ce_loss = -float(np.mean(log_probs[np.arange(n_samples), y]))
    l2_loss = 0.5 * weight_decay * float(
        np.sum(params["W1"] ** 2) + np.sum(params["W2"] ** 2)
    )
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
    l2_loss = 0.5 * weight_decay * float(
        np.sum(params["W1"] ** 2) + np.sum(params["W2"] ** 2)
    )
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
```

#### 5.4.6 `src/deep_neural_network/application/sampling.py`
```python
"""Assignment 1 seeded gallery (10-15) & probe (5-10) sampling and evaluation metrics."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.errors import ProtocolSamplingError
from deep_neural_network.domain.models import (
    EvaluationMetrics,
    RawFaceDataset,
    SampledSplit,
    SamplingConfig,
    SubjectMetric,
)


def sample_assignment1_split(
    dataset: RawFaceDataset,
    config: SamplingConfig,
) -> SampledSplit:
    """Sample K in [10,15] gallery subjects, split train/holdout, and sample M in [5,10] probe subjects."""
    unique_labels = np.unique(dataset.labels)
    total_subjects = int(unique_labels.size)
    if total_subjects < config.gallery_size:
        raise ProtocolSamplingError(
            f"Dataset has only {total_subjects} distinct subjects, fewer than gallery_size={config.gallery_size}."
        )

    rng = np.random.default_rng(config.seed)
    chosen_raw_labels = np.sort(
        rng.choice(unique_labels, size=config.gallery_size, replace=False)
    )

    class_subject_ids: list[str] = []
    train_imgs: list[NDArray[np.float32]] = []
    train_lbls: list[NDArray[np.int64]] = []
    test_imgs_by_class: dict[int, NDArray[np.float32]] = {}
    test_lbls_by_class: dict[int, NDArray[np.int64]] = {}

    for local_cls, raw_label_val in enumerate(chosen_raw_labels):
        raw_idx = int(raw_label_val)
        class_subject_ids.append(dataset.subject_ids[raw_idx])
        subject_indices = np.flatnonzero(dataset.labels == raw_idx)
        n_count = int(subject_indices.size)
        if n_count < 2:
            raise ProtocolSamplingError(
                f"Subject '{dataset.subject_ids[raw_idx]}' has {n_count} images; need >= 2 for train/test split."
            )

        perm = rng.permutation(subject_indices)
        n_train = max(1, min(n_count - 1, int(round(n_count * config.train_ratio))))
        tr_idx = perm[:n_train]
        te_idx = perm[n_train:]

        train_imgs.append(dataset.images[tr_idx])
        train_lbls.append(np.full((tr_idx.size,), local_cls, dtype=np.int64))
        test_imgs_by_class[local_cls] = dataset.images[te_idx]
        test_lbls_by_class[local_cls] = np.full((te_idx.size,), local_cls, dtype=np.int64)

    probe_local_classes = tuple(
        int(c)
        for c in np.sort(
            rng.choice(
                np.arange(config.gallery_size, dtype=np.int64),
                size=config.probe_size,
                replace=False,
            )
        )
    )

    x_train = np.concatenate(train_imgs, axis=0)
    y_train = np.concatenate(train_lbls, axis=0)
    x_gallery_test = np.concatenate(
        [test_imgs_by_class[c] for c in range(config.gallery_size)], axis=0
    )
    y_gallery_test = np.concatenate(
        [test_lbls_by_class[c] for c in range(config.gallery_size)], axis=0
    )
    x_probe_test = np.concatenate(
        [test_imgs_by_class[c] for c in probe_local_classes], axis=0
    )
    y_probe_test = np.concatenate(
        [test_lbls_by_class[c] for c in probe_local_classes], axis=0
    )

    return SampledSplit(
        class_subject_ids=tuple(class_subject_ids),
        probe_class_indices=probe_local_classes,
        x_train=x_train,
        y_train=y_train,
        x_gallery_test=x_gallery_test,
        y_gallery_test=y_gallery_test,
        x_probe_test=x_probe_test,
        y_probe_test=y_probe_test,
    )


def compute_evaluation_metrics(
    *,
    y_probe_true: NDArray[np.int64],
    probe_proba: NDArray[np.float64],
    y_gallery_true: NDArray[np.int64],
    gallery_proba: NDArray[np.float64],
    class_subject_ids: tuple[str, ...],
    probe_class_indices: tuple[int, ...],
) -> EvaluationMetrics:
    """Compute probe top-1/top-3 recognition rate, full gallery accuracy, confusion matrix & macro-F1."""
    num_classes = len(class_subject_ids)
    probe_preds = np.argmax(probe_proba, axis=1)
    gallery_preds = np.argmax(gallery_proba, axis=1)

    probe_acc = float(np.mean(probe_preds == y_probe_true))
    full_gallery_acc = float(np.mean(gallery_preds == y_gallery_true))

    top_k = min(3, num_classes)
    top3_indices = np.argsort(-probe_proba, axis=1)[:, :top_k]
    probe_top3_acc = float(
        np.mean(np.any(top3_indices == y_probe_true[:, np.newaxis], axis=1))
    )

    cm = np.zeros((num_classes, num_classes), dtype=np.int64)
    for truth, pred in zip(y_probe_true, probe_preds, strict=True):
        cm[int(truth), int(pred)] += 1

    probe_set = set(probe_class_indices)
    per_subject: list[SubjectMetric] = []
    probe_f1s: list[float] = []

    for cls_idx, subject_id in enumerate(class_subject_ids):
        tp = int(cm[cls_idx, cls_idx])
        fp = int(np.sum(cm[:, cls_idx]) - tp)
        fn = int(np.sum(cm[cls_idx, :]) - tp)
        support = int(np.sum(cm[cls_idx, :]))
        precision = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
        recall = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
        f1 = (
            float(2.0 * precision * recall / (precision + recall))
            if (precision + recall) > 0.0
            else 0.0
        )
        is_probe = cls_idx in probe_set
        if is_probe:
            probe_f1s.append(f1)
        per_subject.append(
            SubjectMetric(
                class_index=cls_idx,
                subject_id=subject_id,
                is_probe=is_probe,
                precision=precision,
                recall=recall,
                f1=f1,
                support=support,
            )
        )

    macro_f1 = float(np.mean(probe_f1s)) if probe_f1s else 0.0
    cm_tuple = tuple(tuple(int(v) for v in row) for row in cm)
    return EvaluationMetrics(
        probe_accuracy=probe_acc,
        probe_top3_accuracy=probe_top3_acc,
        full_gallery_accuracy=full_gallery_acc,
        macro_f1=macro_f1,
        confusion_matrix=cm_tuple,
        per_subject_metrics=tuple(per_subject),
    )
```

#### 5.4.7 `src/deep_neural_network/application/experiment_service.py`
```python
"""Use-case orchestration for single runs and fair NumPy vs PyTorch paired comparisons."""

from __future__ import annotations

from dataclasses import asdict
from datetime import UTC, datetime
import json
from pathlib import Path
import time
import uuid

from deep_neural_network.application.sampling import (
    compute_evaluation_metrics,
    sample_assignment1_split,
)
from deep_neural_network.domain.models import (
    DatasetSource,
    ExperimentRunRecord,
    FeatureConfig,
    RawFaceDataset,
    SampledSplit,
    SamplingConfig,
    TaskSpec,
    TrainingConfig,
)
from deep_neural_network.domain.ports import (
    ArtifactStore,
    DatasetProvider,
    ExperimentRepository,
    TaskEngineRegistry,
)
from deep_neural_network.domain.preprocessing import FeaturePreprocessor, PreprocessorState

PHASE1_TASK_ID = "assgts_1_shallow_face"


class ExperimentService:
    """Application service orchestrating training, paired comparison, and run queries."""

    def __init__(
        self,
        *,
        dataset_provider: DatasetProvider,
        registry: TaskEngineRegistry,
        repository: ExperimentRepository,
        artifact_store: ArtifactStore,
    ) -> None:
        self._dataset_provider = dataset_provider
        self._registry = registry
        self._repository = repository
        self._artifact_store = artifact_store
        self._repository.sync_tasks(self._registry.list_tasks())

    def list_tasks(self) -> tuple[TaskSpec, ...]:
        return self._registry.list_tasks()

    def list_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        limit: int = 50,
    ) -> tuple[ExperimentRunRecord, ...]:
        return self._repository.list_runs(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            limit=limit,
        )

    def get_run(self, run_id: str) -> ExperimentRunRecord | None:
        return self._repository.get_run(run_id)

    def train_single(
        self,
        *,
        dataset_source: DatasetSource,
        sampling_config: SamplingConfig,
        feature_config: FeatureConfig,
        training_config: TrainingConfig,
        data_dir: Path | None = None,
        npz_path: Path | None = None,
        comparison_group_id: str | None = None,
    ) -> ExperimentRunRecord:
        dataset = self._dataset_provider.load(
            dataset_source, data_dir=data_dir, npz_path=npz_path
        )
        split = sample_assignment1_split(dataset, sampling_config)
        prep_state = FeaturePreprocessor.fit(split.x_train, feature_config)
        return self._execute_on_prepared_split(
            dataset=dataset,
            split=split,
            prep_state=prep_state,
            sampling_config=sampling_config,
            feature_config=feature_config,
            training_config=training_config,
            comparison_group_id=comparison_group_id,
        )

    def run_paired_comparison(
        self,
        *,
        dataset_source: DatasetSource,
        sampling_config: SamplingConfig,
        feature_config: FeatureConfig,
        base_training_config: TrainingConfig,
        data_dir: Path | None = None,
        npz_path: Path | None = None,
    ) -> tuple[ExperimentRunRecord, ExperimentRunRecord]:
        """Run numpy_mlp and pytorch_mlp on the exact same sampled subjects and fitted PCA state."""
        dataset = self._dataset_provider.load(
            dataset_source, data_dir=data_dir, npz_path=npz_path
        )
        split = sample_assignment1_split(dataset, sampling_config)
        prep_state = FeaturePreprocessor.fit(split.x_train, feature_config)
        group_id = f"cmp_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"

        numpy_cfg = TrainingConfig(
            engine="numpy_mlp",
            hidden_dim=base_training_config.hidden_dim,
            activation=base_training_config.activation,
            optimizer=base_training_config.optimizer,
            learning_rate=base_training_config.learning_rate,
            weight_decay=base_training_config.weight_decay,
            epochs=base_training_config.epochs,
            batch_size=base_training_config.batch_size,
            seed=base_training_config.seed,
            device="cpu",
        )
        pytorch_cfg = TrainingConfig(
            engine="pytorch_mlp",
            hidden_dim=base_training_config.hidden_dim,
            activation=base_training_config.activation,
            optimizer=base_training_config.optimizer,
            learning_rate=base_training_config.learning_rate,
            weight_decay=base_training_config.weight_decay,
            epochs=base_training_config.epochs,
            batch_size=base_training_config.batch_size,
            seed=base_training_config.seed,
            device=base_training_config.device,
        )
        rec_numpy = self._execute_on_prepared_split(
            dataset=dataset,
            split=split,
            prep_state=prep_state,
            sampling_config=sampling_config,
            feature_config=feature_config,
            training_config=numpy_cfg,
            comparison_group_id=group_id,
        )
        rec_torch = self._execute_on_prepared_split(
            dataset=dataset,
            split=split,
            prep_state=prep_state,
            sampling_config=sampling_config,
            feature_config=feature_config,
            training_config=pytorch_cfg,
            comparison_group_id=group_id,
        )
        return rec_numpy, rec_torch

    def _execute_on_prepared_split(
        self,
        *,
        dataset: RawFaceDataset,
        split: SampledSplit,
        prep_state: PreprocessorState,
        sampling_config: SamplingConfig,
        feature_config: FeatureConfig,
        training_config: TrainingConfig,
        comparison_group_id: str | None,
    ) -> ExperimentRunRecord:
        x_train_feat = FeaturePreprocessor.transform(split.x_train, prep_state)
        x_probe_feat = FeaturePreprocessor.transform(split.x_probe_test, prep_state)
        x_gallery_feat = FeaturePreprocessor.transform(split.x_gallery_test, prep_state)

        engine = self._registry.create_engine(PHASE1_TASK_ID, training_config.engine)
        train_out = engine.fit(
            x_train_feat,
            split.y_train,
            x_probe_feat,
            split.y_probe_test,
            split.num_classes,
            training_config,
        )

        t0 = time.perf_counter()
        probe_proba = engine.predict_proba(x_probe_feat)
        infer_elapsed_ms = (time.perf_counter() - t0) * 1000.0
        per_sample_infer_ms = infer_elapsed_ms / float(max(x_probe_feat.shape[0], 1))
        gallery_proba = engine.predict_proba(x_gallery_feat)

        eval_metrics = compute_evaluation_metrics(
            y_probe_true=split.y_probe_test,
            probe_proba=probe_proba,
            y_gallery_true=split.y_gallery_test,
            gallery_proba=gallery_proba,
            class_subject_ids=split.class_subject_ids,
            probe_class_indices=split.probe_class_indices,
        )

        now_utc = datetime.now(UTC)
        run_id = (
            f"run_{now_utc.strftime('%Y%m%d_%H%M%S')}_{training_config.engine}_{uuid.uuid4().hex[:6]}"
        )
        combined_cfg = {
            "sampling": asdict(sampling_config),
            "feature": {
                **asdict(feature_config),
                "effective_output_dim": prep_state.output_dim,
            },
            "training": asdict(training_config),
        }
        protocol_payload = {
            "class_subject_ids": list(split.class_subject_ids),
            "probe_class_indices": list(split.probe_class_indices),
            "selected_gallery_subjects": list(split.class_subject_ids),
            "selected_probe_subjects": list(split.probe_subject_ids),
            "train_sample_count": int(split.x_train.shape[0]),
            "probe_sample_count": int(split.x_probe_test.shape[0]),
            "gallery_test_sample_count": int(split.x_gallery_test.shape[0]),
        }
        metrics_payload = {
            "probe_accuracy": eval_metrics.probe_accuracy,
            "probe_top3_accuracy": eval_metrics.probe_top3_accuracy,
            "full_gallery_accuracy": eval_metrics.full_gallery_accuracy,
            "macro_f1": eval_metrics.macro_f1,
            "confusion_matrix": [list(r) for r in eval_metrics.confusion_matrix],
            "per_subject_metrics": [asdict(m) for m in eval_metrics.per_subject_metrics],
            "epoch_history": [asdict(e) for e in train_out.epoch_history],
        }
        artifact_metadata: dict[str, object] = {
            "run_id": run_id,
            "task_id": PHASE1_TASK_ID,
            "engine": training_config.engine,
            "input_dim": prep_state.output_dim,
            "num_classes": split.num_classes,
            "class_subject_ids": list(split.class_subject_ids),
            "training_config": asdict(training_config),
        }
        artifact_dir, artifact_sha256 = self._artifact_store.save_run_artifacts(
            run_id,
            engine=engine,
            preprocessor_arrays=prep_state.to_arrays(),
            metadata=artifact_metadata,
        )

        record = ExperimentRunRecord(
            run_id=run_id,
            task_id=PHASE1_TASK_ID,
            comparison_group_id=comparison_group_id,
            engine=training_config.engine,
            dataset_source=dataset.dataset_source,
            dataset_id=dataset.dataset_id,
            seed=sampling_config.seed,
            status="COMPLETED",
            device=train_out.resolved_device,
            primary_metric_name="probe_accuracy",
            primary_accuracy=eval_metrics.probe_accuracy,
            full_gallery_accuracy=eval_metrics.full_gallery_accuracy,
            macro_f1=eval_metrics.macro_f1,
            train_duration_ms=train_out.train_duration_ms,
            infer_latency_ms=per_sample_infer_ms,
            parameter_count=train_out.parameter_count,
            config_json=json.dumps(combined_cfg, ensure_ascii=False),
            protocol_json=json.dumps(protocol_payload, ensure_ascii=False),
            metrics_json=json.dumps(metrics_payload, ensure_ascii=False),
            artifact_dir=artifact_dir,
            artifact_sha256=artifact_sha256,
            created_at=now_utc.isoformat(),
        )
        self._repository.save_run(record)
        return record
```

#### 5.4.8 双引擎适配器与统一注册表（`numpy_shallow.py`、`pytorch_shallow.py`、`registry.py`）
```python
# === File 1: src/deep_neural_network/infra/engines/numpy_shallow.py ===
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
        sgd_opt = (
            SgdMomentumState.create(params)
            if config.optimizer == "sgd_momentum"
            else None
        )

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
        np.savez_compressed(path, **self._params)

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
            raise ArtifactIntegrityError(f"Failed to load NumPy weights from {path}: {exc}") from exc
        if loaded["W1"].shape != (input_dim, config.hidden_dim) or loaded["W2"].shape != (
            config.hidden_dim,
            num_classes,
        ):
            raise ArtifactIntegrityError("Loaded NumPy weight shapes do not match run metadata.")
        self._params = loaded
        self._activation = config.activation


# === File 2: src/deep_neural_network/infra/engines/pytorch_shallow.py ===
"""PyTorch engineering shallow MLP ClassifierEngine adapter."""

from __future__ import annotations

from pathlib import Path
import time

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
    def __init__(self, input_dim: int, hidden_dim: int, num_classes: int, activation: ActivationKind) -> None:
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
        return self.fc2(self.act(self.fc1(x)))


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
            raise ArtifactIntegrityError(f"Failed to load PyTorch weights from {path}: {exc}") from exc
        self._device = torch.device("cpu")
        model.to(self._device)
        model.eval()
        self._model = model


# === File 3: src/deep_neural_network/infra/registry.py ===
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
                title="Assignment 2: Deep Network Image Recognition (Animals / Vehicles / Buildings)",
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
                f"Task '{task_id}' (Phase {spec.phase}) is currently '{spec.status}' and reserved for Phase 2."
            )
        key = (task_id, engine_name)
        if key not in self._factories:
            raise ValidationError(
                f"Unsupported engine '{engine_name}' for task '{task_id}'; allowed: {spec.supported_engines}."
            )
        return self._factories[key]()
```

### 5.5 Worker 外围修缮与工程装配清单（围绕 5.4 核心代码实施）
Worker 在原样落地 5.4 节核心模块后，只需聚焦完成以下 6 个外围工程模块与测试闭环：
1. **`infra/datasets.py`**：
   - `PillowImageCodec`：使用 `PIL.Image.open(io.BytesIO(raw_bytes))` 校验尺寸（拒绝空字节、损坏流或单边 `> 4096` 像素，抛出 `DatasetError`），`.convert("L").resize((64, 64), Image.Resampling.BILINEAR)` 归一化为 `float32` `[0, 1]`；`encode_preview_png_base64` 将 `(64, 64)` 矩阵转为 `uint8` PNG 并返回无换行的 Base64 字符串。
   - `FaceDatasetProvider`：`olivetti` 模式优先读 `data/cache/olivetti_faces.npz`（`allow_pickle=False`），若传入 `npz_path` 则校验导入并写入缓存，否则调用 `fetch_olivetti_faces(data_home=...)` 并固化缓存（外网失败如实抛 `DatasetError`）；`directory` 模式按排序扫描 `<data_dir>/<subject_id>/*.{png,jpg,jpeg,pgm,bmp}`。
   - `export_synthetic_face_directory(out_dir, num_subjects=16, images_per_subject=10, seed=42)`：生成不同椭圆脸轮廓、眼距、眉倾角、鼻梁与嘴部曲线叠加微小姿态偏移和噪声的 `64×64` PNG 目录，供离线演练与 `pytest` 夹具使用。
2. **`infra/artifact_store.py`**：在 `data/artifacts/<run_id>/` 保存 `engine.weights_filename`、`preprocessor.npz` 与 `metadata.json`，按文件名排序计算文件内容聚合 SHA-256；`load_run_artifacts` 在校验实时聚合 SHA-256 与 `expected_sha256` 完全一致后才返回权重路径与字典（不一致立即抛 `ArtifactIntegrityError`）。
3. **`infra/sqlite_repo.py`**：使用 `contextlib.closing(sqlite3.connect(db_path))`，开启 `PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;`，幂等建表 `schema_migrations`、`tasks`、`experiment_runs`（字段严格对齐 `ExperimentRunRecord`）及索引 `idx_runs_task_created`、`idx_runs_comparison_group`。
4. **`application/inference_service.py`**：按 `run_id`（或最新 `COMPLETED` 运行）查询记录 -> `artifact_store.load_run_artifacts` 校验哈希 -> `ImageCodec` 解码与生成预览 Base64 -> `FeaturePreprocessor.transform` -> `engine.load_weights` & `predict_proba` -> 组装降序 Top-K `InferenceOutput`。
5. **`interfaces/container.py` & `interfaces/cli.py`**：唯一组合根 `build_container(db_path, artifacts_dir, cache_dir)` 与 `argparse` CLI `dnn`（子命令：`tasks`、`export-offline-sample`、`train`、`compare`、`runs`、`show-run`、`infer`，统一支持 `--format table` 与 `--format json`）。
6. **`tests/` 全套单元与集成测试**：验证 AST 分层零越界、有限差分梯度 `< 1e-6`、抽样零泄漏与可复现、`.npz`/`.pt` 安全反序列化及篡改拒绝、CLI+SQLite 离线端到端闭环。

## 6. File Scope
### Write Boundaries
- MODIFY `.gitignore`
- MODIFY `AgentContext/BuildAndTest.md`
- CREATE `pyproject.toml`
- CREATE `uv.lock`
- CREATE `.python-version`
- CREATE `src/deep_neural_network/**`
- CREATE `tests/**`
- CREATE `AgentContext/RoleModelPolicy.md`

### Forbidden
- `.agents/**`
- `scripts/workflow-cli.py`
- `scripts/workflow_kit/**`
- `AGENTS.md`
- `.gitattributes`
- `README.md`
- `LICENSE`
- `docs/assignments/**`
- `AgentContext/WorkflowLock.toml`
- `AgentContext/WorkflowProfile.toml`
- `AgentContext/Architecture.md`
- `AgentContext/ModuleMap.md`
- `AgentContext/Dependencies.md`
- `AgentContext/ProjectOverview.md`
- `AgentContext/CodingStandards.md`
- `AgentContext/DecisionLog.md`
- `AgentContext/KnownIssues.md`
- `AgentContext/AgentReadme.md`
- `AgentContext/Tasks/Templates/**`
- `src/deep_neural_network/interfaces/api/**`
- `frontend/**`

### Read Policy
- REPO_READ_ONLY_EXCEPT_SENSITIVE

### Protected Changes
- 修改 `AGENTS.md`、`.gitignore`、`.gitattributes`、`README.md` 中任何 `AGENT_WORKFLOW_KIT` 托管块内部内容必须立即停止并升版重审
- 修改 `AgentContext/RoleModelPolicy.md` 的任何字节（偏离基线 SHA-256 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`）必须立即停止并报告
- 擅自删改第 5.4 节核心领域模型字段、反向传播梯度方程、SVD-PCA 无泄漏变换或抽样协议不变量必须停止并请示 Planner
- 新增第 4 章锁定范围之外的任何第三方依赖（如 `opencv-python`、`torchvision`、`fastapi`、`sqlalchemy` 等）或提前写入 `interfaces/api/**`、`frontend/**` 必须停止并升版重审

## 7. Execution Steps
| # | 前置条件 | 路径/位置 | 操作 | 预期结果 | 检查方式 |
| --- | --- | --- | --- | --- | --- |
| 1 | `Plan-v02.md` 已获 CEO 改为 `APPROVED` 且 `ApprovalRecord.md` 校验通过；已切至独立分支 `ai/GD-2026-0001`（或遵照 CEO 批准条件） | `.gitignore`、`pyproject.toml`、`.python-version`、`uv.lock` | 在 `.gitignore` 的 `# END AGENT_WORKFLOW_KIT:core:core` 之后追加 `.venv/`、`data/`、`*.sqlite3*`、`.pytest_cache/`、`.mypy_cache/`、`.ruff_cache/`、`dist/`、`build/`、`*.egg-info/`、`node_modules/`；编写 `pyproject.toml`（配置 `dnn = "deep_neural_network.interfaces.cli:main"`，排除 `AgentContext` 与 `scripts`）；运行 `uv sync` | `.venv` 与 `uv.lock` 就绪，工作流托管块无漂移 | `python scripts/workflow-cli.py doctor .` 与 `uv run python --version` 均退出码 0 |
| 2 | Step 1 环境就绪 | `src/deep_neural_network/domain/`、`application/`、`infra/engines/`、`infra/registry.py` | 按第 5.4.1–5.4.8 节基准代码原样落盘 8 个核心模块及各包 `__init__.py`，运行 `mypy` 校验核心骨架零类型错误 | 核心框架与双引擎算法骨架 100% 通过类型检查 | `uv run mypy src` 退出码 0 |
| 3 | Step 2 核心代码就位 | `src/deep_neural_network/infra/{datasets,artifact_store,sqlite_repo}.py` 与 `application/inference_service.py` | 按第 5.5 节契约围绕 `domain.ports` 实现数据集/图像编解码适配器、产物存储（SHA-256 强校验）、SQLite WAL 仓储与单图 Top-K 推理服务 | 外围基础设施与推理服务全部对齐 `Protocol` 契约 | `uv run mypy src` 退出码 0 |
| 4 | Step 3 适配器就位 | `src/deep_neural_network/interfaces/{container,cli}.py` | 实现唯一组合根 `container.py` 与 `cli.py`（`tasks`、`export-offline-sample`、`train`、`compare`、`runs`、`show-run`、`infer`），支持 `table`/`json` 输出与清晰错误退出码 | CLI 子命令正常装配并输出 Phase 1/2 任务槽位 | `uv run dnn tasks --format json` 退出码 0 |
| 5 | Step 4 CLI 可运行 | `tests/` | 编写 `conftest.py`、`test_architecture_boundaries.py`（AST 依赖审计）、`test_preprocessing_and_sampling.py`、`test_numpy_and_pytorch_engines.py`（直接调用 `numerical_gradient_check` 断言 `< 1e-6`）及 `test_cli_sqlite_pipeline.py`，并用 `ruff` / `mypy` 修缮全仓格式与类型 | 离线测试全绿，`ruff` 与 `mypy` 零告警 | `uv run ruff check src tests`、`uv run ruff format --check src tests`、`uv run mypy src tests`、`uv run pytest -v` 全部退出码 0 |
| 6 | Step 5 门禁全绿 | `AgentContext/BuildAndTest.md` 与本地 `data/` | 将实测验证的机器门禁命令登记至 `AgentContext/BuildAndTest.md`；执行离线目录与 Olivetti 标准库 `uv run dnn compare`、`dnn infer` 端到端实跑；复核 `RoleModelPolicy.md` SHA-256 与 Diff 边界 | 门禁文档、SQLite 记录、产物哈希与 Diff 全部合规 | 执行第 10 章全部命令并输出 `ExecutionReport-A01.md` |

## 8. Engineering Rules
- **核心代码修缮纪律**：第 5.4 节核心模块是架构与算法基准；Worker 可修缮 import 排序、行宽格式、补充 docstring 或在 `application`/`infra` 边缘补齐辅助方法，严禁修改 `compute_loss_and_gradients`、`FeaturePreprocessor.fit`、`sample_assignment1_split` 的核心数学语义。
- **句柄确定性释放**：所有 `sqlite3.connect(...)` 必须包裹在 `with contextlib.closing(sqlite3.connect(...)) as conn:` 中并在关闭前显式 `conn.commit()`，杜绝 Windows 文件锁残留；所有文件流与 `np.load` 必须使用 `with` 上下文管理器。
- **反序列化与输入安全**：`np.load` 一律显式 `allow_pickle=False`；`torch.load` 一律显式 `weights_only=True`；禁止 `except Exception: pass` 吞异常；CLI 捕获 `DomainError` 后打印明确原因到 `stderr` 并返回退出码 `2`。
- **随机可控与零数据泄漏**：禁止调用全局 `np.random.seed()` 或 `random.seed()`；`FeaturePreprocessor.fit` 严禁接触 `x_probe_test` 或 `x_gallery_test`。
- **托管块与策略文件保护**：严禁触碰 `.gitignore` 托管块内部行；严禁改动 `AgentContext/RoleModelPolicy.md` 的任何字节。

## 9. Acceptance Criteria
| AC | Class | Executor | Criterion | Primary Evidence |
| --- | --- | --- | --- | --- |
| AC-01 | WORKER_AUTOMATABLE | WORKER | 工作流套件与基线完整性门禁：`python scripts/workflow-cli.py doctor .` 与 `python scripts/workflow-cli.py status .` 退出码均为 0（`.gitignore` 托管块无漂移）；`AgentContext/RoleModelPolicy.md` 的 SHA-256 严格等于 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`；`AgentContext/BuildAndTest.md` 已完整登记经实测的 `uv` 静态检查、测试与 CLI 命令。 | COMMAND+EXIT_CODE+HASH+DIFF |
| AC-02 | WORKER_AUTOMATABLE | WORKER | 核心基准代码落地、四层单向依赖与 Phase 2 扩展槽：`uv sync` 在项目 `.venv`（Python 3.13.9）成功装配且无越界依赖；第 5.4 节 8 个核心模块完整落地并通过 AST 架构边界测试（`domain` 零 I/O 与外部框架导入、`application` 零 `infra`/`interfaces` 导入）；`uv run dnn tasks --format json` 退出码 0 且同时返回 `assgts_1_shallow_face`（`ACTIVE`）与 `assgts_2_deep_vision`（`PLANNED`）。 | COMMAND+EXIT_CODE+TEST_RESULT+RUNTIME_OUTPUT |
| AC-03 | WORKER_AUTOMATABLE | WORKER | 静态质量与严格类型检查全绿：`uv run ruff check src tests`、`uv run ruff format --check src tests`、`uv run mypy src tests` 全部 0 error / 0 warning，退出码均为 0。 | COMMAND+EXIT_CODE+LOG |
| AC-04 | WORKER_AUTOMATABLE | WORKER | 手写 NumPy 浅层网络解析反向传播与零泄漏特征工程验证：调用 `numerical_gradient_check` 在 `relu`、`tanh`、`sigmoid` 三种激活函数及 L2 正则下解析梯度与中心有限差分数值梯度的相对误差全部 `< 1e-6`；`FeaturePreprocessor` 仅在训练集拟合并支持 `allow_pickle=False` 的 `.npz` 无损往返加载（最大绝对误差 `< 1e-6`）。 | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-05 | WORKER_AUTOMATABLE | WORKER | 作业 1 随机抽样协议与标准/离线双数据源契约：`sample_assignment1_split` 严格执行“随机抽 10-15 人建样本库、从样本库随机抽 5-10 人构建留出 Probe 测试集且训练/测试样本零重叠”，相同 `seed` 两次运行 100% 一致；支持 `olivetti` 标准库与 `directory` 离线本地目录切换，对人数 `< 10`、越界参数或损坏图像抛出明确领域错误并以非零退出码拒绝。 | COMMAND+EXIT_CODE+TEST_RESULT+RUNTIME_OUTPUT |
| AC-06 | WORKER_AUTOMATABLE | WORKER | NumPy vs PyTorch 同基准配对训评、SQLite 持久化与单图 CLI 推理闭环：`uv run dnn compare` 在同一 `seed`、同一抽样划分与预处理器下完成 `numpy_mlp` 与 `pytorch_mlp` 训练评测（Olivetti 标准库默认配置 `seed=42, gallery_size=12, probe_size=8` 下双引擎 Probe 识别率均 `>= 0.75`；若本机无外网访问 Figshare，须如实记录原始网络错误并在离线目录模式完成同流程闭环验证）；SQLite `experiment_runs` 表持久化共享 `comparison_group_id` 的两条完整记录（含超参、收敛曲线、混淆矩阵、逐人指标与产物 SHA-256）；`uv run dnn infer --format json` 使用 `.npz` 与 `.pt`（`weights_only=True`）对测试人脸输出合法 Top-K 置信度与 Base64 预处理预览图。 | COMMAND+EXIT_CODE+RUNTIME_OUTPUT+HASH |
| AC-07 | WORKER_AUTOMATABLE | WORKER | 全量离线自动化测试套件门禁：在无外网依赖条件下执行 `uv run pytest -v` 全部通过（0 failed，覆盖 AST 架构边界、梯度校验、抽样不变量、双引擎收敛与产物篡改拒绝、CLI+SQLite 集成闭环，且 Windows 下无 SQLite 文件锁残留）。 | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-08 | CEO_MANUAL_ACCEPTANCE | CEO | CEO 审阅核心框架落地代码质量、`uv run dnn runs --format table` 双引擎对比输出及为 `GD-2026-0002` / `GD-2026-0003` 预留的服务与数据契约，确认满足作品集标准与作业 1 实验要求。 | RUNTIME_OUTPUT+OBSERVATION |

## 10. Test Plan
| AC | Command / Action | CWD | Expected |
| --- | --- | --- | --- |
| AC-01 | `python scripts/workflow-cli.py doctor . ; python scripts/workflow-cli.py status . ; (Get-FileHash AgentContext/RoleModelPolicy.md -Algorithm SHA256).Hash.ToLower()` | `.` | `doctor` 与 `status` 均 exit 0 且 `modified=0 missing=0 invalid=0`；输出哈希精确匹配 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20` |
| AC-02 | `uv sync --frozen ; uv run pytest tests/unit/test_architecture_boundaries.py -v ; uv run dnn tasks --format json` | `.` | 全部 exit 0；JSON 同时包含 `assgts_1_shallow_face`（`ACTIVE`）与 `assgts_2_deep_vision`（`PLANNED`） |
| AC-03 | `uv run ruff check src tests ; uv run ruff format --check src tests ; uv run mypy src tests` | `.` | 3 条命令全部 exit 0，0 error，0 warning |
| AC-04 | `uv run pytest tests/unit/test_numpy_and_pytorch_engines.py -v` | `.` | exit 0；`relu`/`tanh`/`sigmoid` 有限差分梯度相对误差断言 `< 1e-6` 与 `.npz` 往返加载断言全部 PASS |
| AC-05 | `uv run pytest tests/unit/test_preprocessing_and_sampling.py -v` | `.` | exit 0；10-15 人样本库 / 5-10 人测试集抽样复现性、零重叠、零数据泄漏及越界参数拒绝用例全部 PASS |
| AC-06 | `uv run dnn export-offline-sample --out-dir data/samples/offline_faces --num-subjects 15 --images-per-subject 10 --seed 42 ; uv run dnn compare --dataset-source directory --data-dir data/samples/offline_faces --seed 42 --gallery-size 12 --probe-size 8 --format json ; uv run dnn compare --dataset-source olivetti --seed 42 --gallery-size 12 --probe-size 8 --format json ; uv run dnn infer --image data/samples/offline_faces/s00/img_00.png --top-k 5 --format json` | `.` | 离线目录 `compare` 与 `infer` 均 exit 0 并写入 SQLite；`olivetti` 标准库 `compare` 在网络可达时 exit 0 且双引擎 `probe_accuracy >= 0.75`；`infer` 输出含 `top_k` 与非空 `preprocessed_preview_png_base64` |
| AC-07 | `uv run pytest -v` | `.` | exit 0，全量单元与集成测试 100% PASS，无跳过核心断言，无临时目录 `PermissionError` |
| AC-08 | CEO 在终端审阅 `uv run dnn runs --format table` 输出、`src/deep_neural_network/` 代码实现与 `Acceptance.md` 事实表 | `.` | CEO 确认核心算法准确、双实现对照指标清晰且可无缝推进 `GD-2026-0002` |

## 11. Risks
| 风险 | 影响 | 概率 | 缓解 |
| --- | --- | --- | --- |
| Worker（轻量模型）在施工中误改反向传播或 PCA 数学细节引发隐蔽精度退化 | 高（破坏双引擎对照科学性） | 低 | 第 5.4 节已由 Planner 直接锁定经过实测验算（梯度相对误差 `< 2.1e-9`）的核心代码，并在 `AC-04` 用 `< 1e-6` 有限差分断言硬性兜底。 |
| Figshare 外网波动导致 `fetch_olivetti_faces` 首次下载超时 | 中（阻塞在线拉取，不影响框架与离线模式） | 中 | `pytest` 100% 使用本地离线夹具；`datasets.py` 优先读 `data/cache/olivetti_faces.npz` 并支持 `--npz-path` 与 `directory` 模式，失败如实报错不造假。 |
| Windows 下 SQLite 连接未及时关闭导致 `pytest` 临时目录报 `WinError 32` | 中（集成测试清理失败） | 中 | 第 8 章强制使用 `contextlib.closing(sqlite3.connect(...))` 并在关闭前提交事务。 |
| 修改 `.gitignore` 误触 `AGENT_WORKFLOW_KIT` 托管块或误改 `RoleModelPolicy.md` | 高（破坏套件锁与策略基线） | 低 | 仅在 `# END` 标记后追加忽略规则，`AC-01` 同时运行 `doctor .`、`status .` 与 `RoleModelPolicy.md` SHA-256 精确核验。 |

## 12. Rollback
- **基线坐标**：分支 `main`，Base Commit `bb13acf407ee40428f1ccbd3c9db70273f0be1b5`（保留未提交的 `AgentContext/RoleModelPolicy.md`、`AgentContext/ProjectBoard.md` 与 `AgentContext/Tasks/GD-2026-0001/`）。
- **精确无损回滚步骤（禁止全仓 `git clean -fd` 或 `git reset --hard`）**：
  1. 恢复已跟踪文件：`git checkout -- .gitignore AgentContext/BuildAndTest.md`
  2. 删除本单新建路径（PowerShell）：
     `Remove-Item -Recurse -Force -ErrorAction SilentlyContinue pyproject.toml, uv.lock, .python-version, src, tests, data, .venv, .pytest_cache, .mypy_cache, .ruff_cache`
  3. 验证完整性：运行 `python scripts/workflow-cli.py doctor .`（期望 `✓ doctor OK`）并核验 `(Get-FileHash AgentContext/RoleModelPolicy.md -Algorithm SHA256).Hash.ToLower()` 仍为 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`。

## 13. Open Questions
- **阻塞问题**：无（核心框架与算法代码已内嵌锁定于第 5.4 节，可直接交 CEO 审批并派发 Worker）。
- **非阻塞假设 1（Phase 1 三棒推进）**：本单验收后由 Secretary 依次登记 `GD-2026-0002`（FastAPI 后端）与 `GD-2026-0003`（React/Vite 前端）；后续两棒若同样需要 Planner 在计划书中直接给出核心路由/组件基准代码，均延续本版模式。
- **非阻塞假设 2（`RoleModelPolicy.md` 基线兼容）**：保持 `Base Commit = bb13acf407ee40428f1ccbd3c9db70273f0be1b5`，Watchdog 在 `Acceptance.md` 的 `Unplanned Change Review` 中将 `AgentContext/RoleModelPolicy.md` 标为 `JUSTIFIED`（CEO 预置未跟踪策略文件，SHA-256 未变）。

## 14. Approval
- Decision: PENDING
- 供 CEO 审阅批准后填写（并同步生成 `ApprovalRecord.md`，Planner 与 Worker 不得代填）：
  - Plan Version:
  - Approved Write Boundaries:
  - Explicitly Forbidden:
  - Computer-Use Authorization:
  - Conditions:
  - Branch / Base Commit:
  - Approver:
  - Approval Time:
