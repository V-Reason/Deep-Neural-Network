# ModuleMap — Deep-Neural-Network

| 路径 | 模块 | 职责 | 公共入口 | 备注 |
| --- | --- | --- | --- | --- |
| `src/deep_neural_network/domain/errors.py` | `domain.errors` | 领域异常体系（零外部依赖） | `DomainError` 及子类 | VERIFIED |
| `src/deep_neural_network/domain/models.py` | `domain.models` | 不可变领域数据契约（含 Phase 2 扩展槽模型） | `TaskSpec`, `ExperimentRunRecord`, `InferenceResult` 等 | VERIFIED |
| `src/deep_neural_network/domain/ports.py` | `domain.ports` | 六大基础设施 `Protocol` 抽象端口 | `DatasetLoaderPort`, `ModelEnginePort`, `ExperimentRepositoryPort` 等 | VERIFIED |
| `src/deep_neural_network/domain/preprocessing.py` | `domain.preprocessing` | 无泄漏 Z-score + 确定性符号对齐 SVD-PCA | `FeaturePreprocessor` | VERIFIED |
| `src/deep_neural_network/domain/numpy_mlp_core.py` | `domain.numpy_mlp_core` | 纯手写浅层 MLP 前向/解析反向传播/有限差分校验/Adam & SGD | `NumpyShallowMLP`, `numerical_gradient_check` | VERIFIED |
| `src/deep_neural_network/application/sampling.py` | `application.sampling` | 作业 1 (10–15 / 5–10) 可复现抽样与指标计算 | `sample_assignment1_split` | VERIFIED |
| `src/deep_neural_network/application/experiment_service.py` | `application.experiment_service` | 单模型训评与双引擎同基准配对对比编排 | `ExperimentService` | VERIFIED |
| `src/deep_neural_network/application/inference_service.py` | `application.inference_service` | 产物 SHA-256 校验 + 单图预处理预览 + Top-K 推理 | `InferenceService` | VERIFIED |
| `src/deep_neural_network/infra/registry.py` | `infra.registry` | 任务与引擎注册表（Phase 1 激活 + Phase 2 预留） | `InMemoryRegistry` / 工厂函数 | VERIFIED |
| `src/deep_neural_network/infra/engines/numpy_shallow.py` | `infra.engines.numpy_shallow` | NumPy 浅层引擎适配器（`.npz allow_pickle=False`） | `NumpyShallowEngine` | VERIFIED |
| `src/deep_neural_network/infra/engines/pytorch_shallow.py` | `infra.engines.pytorch_shallow` | PyTorch 同构浅层引擎适配器（`.pt weights_only=True`） | `PyTorchShallowEngine` | VERIFIED |
| `src/deep_neural_network/infra/datasets.py` | `infra.datasets` | Olivetti 缓存加载 + `directory` 本地离线目录 + 合成样本导出 | `FaceDatasetLoader` | VERIFIED |
| `src/deep_neural_network/infra/artifact_store.py` | `infra.artifact_store` | 产物目录原子保存与聚合 SHA-256 校验 | `LocalArtifactStore` | VERIFIED |
| `src/deep_neural_network/infra/sqlite_repo.py` | `infra.sqlite_repo` | SQLite WAL 仓储（`tasks` + `experiment_runs`） | `SqliteExperimentRepository` | VERIFIED |
| `src/deep_neural_network/interfaces/container.py` | `interfaces.container` | 全项目唯一依赖注入组合根 | `build_container` | VERIFIED |
| `src/deep_neural_network/interfaces/cli.py` | `interfaces.cli` | `dnn` CLI（`tasks`/`export-offline-sample`/`train`/`compare`/`runs`/`show-run`/`infer`/`serve`） | `main` | VERIFIED |
| `src/deep_neural_network/interfaces/api/` | `interfaces.api` | FastAPI `/api/v1/*` 只读看板、内置样本与单图推理协议层（`app`/`routes`/`schemas`/`errors`/`samples`/`settings`） | `create_app` | VERIFIED |
| `tests/` | `tests` | AST 架构边界、数值梯度校验、抽样、双引擎、CLI+SQLite 与 FastAPI 离线集成测试 | `uv run pytest -v` (34 passed) | VERIFIED |
| `frontend/` | `frontend` | React 19 + TypeScript + Vite 作品集展示与实时推理前端及 Vitest 离线测试套件 | `npm --prefix frontend run dev` / `build` / `test` (14 passed) | VERIFIED |
