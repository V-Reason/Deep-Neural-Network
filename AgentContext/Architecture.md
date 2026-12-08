# Architecture — Deep-Neural-Network

## 分层与依赖

采用严格四层单向依赖架构（已由 `tests/unit/test_architecture_boundaries.py` AST 静态测试强制门禁，VERIFIED）：

```text
interfaces (container, cli, api)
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

- `src/deep_neural_network/interfaces/container.py` 是全项目的唯一依赖注入组合根，统一装配 `TaskRegistry`、`DatasetLoader`、`ArtifactStore`、`SqliteExperimentRepository`、`ExperimentService` 与 `InferenceService`。`interfaces/cli.py` 与 `interfaces/api/app.py` 均直接复用该组合根。

## 生命周期 / 数据流

1. **训评入库流（CLI）**：`cli.py` -> `ExperimentService` -> `datasets.py`（Olivetti 缓存或 `directory` 离线目录）-> `sampling.py`（作业 1 10–15 / 5–10 零重叠划分）-> `FeaturePreprocessor`（训练集无泄漏 Z-score + 符号对齐 SVD-PCA）-> `numpy_mlp` / `pytorch_mlp` 双引擎同基准训练评测 -> `artifact_store.py`（`.npz allow_pickle=False` / `.pt weights_only=True` + 聚合 SHA-256）-> `sqlite_repo.py`（`data/experiments.sqlite3`，WAL 模式 + `foreign_keys=ON` + `contextlib.closing`）。
2. **单图推理与看板查询流（CLI & FastAPI `/api/v1/*`）**：
   - `dnn serve` 启动 `interfaces/api/app.py`（Uvicorn ASGI），提供 9 条只读 `GET`（`/health`、`/tasks`、`/runs`、`/runs/{run_id}`、`/comparisons`、`/comparisons/latest`、`/comparisons/{group_id}`、`/samples`、`/samples/{sample_id}/image`）与 1 条无状态 `POST /api/v1/infer`（5 MB 硬限上传），复用 `InferenceService` 校验产物 SHA-256 并返回 Top-K 置信度与 `64×64` Base64 预处理预览图；所有领域异常统一映射为 `ErrorResponseDto`；默认放行 Vite 开发/预览 CORS。
3. **Web 作品集展示台（`frontend/`）**：独立 React 19 + TypeScript + Vite SPA，通过 Vite `/api` 代理或 `VITE_API_BASE_URL` 对接 FastAPI `/api/v1/*` 全部 10 条只读与推理契约，提供双引擎对比看板（SVG 收敛曲线 + 混淆矩阵）、实时推理实验室、实验历史台账与总览扩展槽视图。
4. **Phase 2 扩展槽**：`infra/registry.py` 与 SQLite `tasks` 表已同时维护 `assgts_1_shallow_face` (`ACTIVE`) 与 `assgts_2_deep_vision` (`PLANNED`)。
