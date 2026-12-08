# Architecture — Deep-Neural-Network

## 分层与依赖

采用严格四层单向依赖架构（已由 `tests/unit/test_architecture_boundaries.py` AST 静态测试强制门禁，VERIFIED）：

```text
interfaces (container, cli, [api in GD-2026-0002])
    ├──> application (sampling, experiment_service, inference_service)
    │        └──> domain (errors, models, ports, preprocessing, numpy_mlp_core)
    └──> infra (registry, engines/*, datasets, artifact_store, sqlite_repo)
             └──> domain / application
```

- `domain/`：仅允许 Python 标准库与 `numpy`；严禁 I/O、数据库、网络、`torch`、`PIL`、`sklearn` 等外部副作用。
- `application/`：仅允许 Python 标准库与 `domain/`；严禁导入 `infra/` 或 `interfaces/`。
- `infra/`：实现 `domain.ports` 定义的六大 `Protocol` 抽象端口。
- `interfaces/`：对外协议层（CLI、后续 FastAPI），通过唯一组合根装配服务。

## 组合根

- `src/deep_neural_network/interfaces/container.py` 是全项目的唯一依赖注入组合根，统一装配 `TaskRegistry`、`DatasetLoader`、`ArtifactStore`、`SqliteExperimentRepository`、`ExperimentService` 与 `InferenceService`。后续 Phase 1B FastAPI 后端应直接复用该组合根，避免重复拼装基础设施依赖。

## 生命周期 / 数据流

1. **训评入库流（CLI）**：`cli.py` -> `ExperimentService` -> `datasets.py`（Olivetti 缓存或 `directory` 离线目录）-> `sampling.py`（作业 1 10–15 / 5–10 零重叠划分）-> `FeaturePreprocessor`（训练集无泄漏 Z-score + 符号对齐 SVD-PCA）-> `numpy_mlp` / `pytorch_mlp` 双引擎同基准训练评测 -> `artifact_store.py`（`.npz allow_pickle=False` / `.pt weights_only=True` + 聚合 SHA-256）-> `sqlite_repo.py`（`data/experiments.sqlite3`，WAL 模式 + `foreign_keys=ON` + `contextlib.closing`）。
2. **单图推理流（CLI / 后续 API）**：输入图像字节或路径 -> `InferenceService` -> 校验产物 SHA-256 -> 安全反序列化预处理器与模型权重 -> 返回 Top-K 置信度与 Base64 预处理预览图。
3. **Phase 2 扩展槽**：`infra/registry.py` 与 SQLite `tasks` 表已同时维护 `assgts_1_shallow_face` (`ACTIVE`) 与 `assgts_2_deep_vision` (`PLANNED`)。
