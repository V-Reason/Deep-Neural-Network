# TASK BRIEF — Phase 1B：FastAPI 只读实验看板与实时单图推理后端（`/api/v1/*`）

Task ID: GD-2026-0002
Workflow Version: v4.0
Project Profile: core@4.0.0 + generic@4.0.0
Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
Project / Engine / Tool Version: Deep-Neural-Network / Python 3.13.9 (uv 0.11.19) + SQLite 3.50.4 (builtin)

Task Level: L2（初判：新增 FastAPI HTTP 协议层、依赖注入接入与全量 API 集成测试，需为 Phase 1C React/Vite 前端锁定清晰 OpenAPI 契约）    Risk Level: R1（初判：基于已验收提交 `9100850` 增量扩展 `interfaces/api/**`，需新增 Web 依赖并严守四层单向依赖边界）

1. 我想实现什么（Objective）
   作为 Phase 1 三棒计划的 **第 2 棒（Phase 1B）**，在已验收的 Phase 1A 核心底座（`GD-2026-0001`，commit `9100850`）之上，构建 **FastAPI 后端服务（`/api/v1/*`）**，提供：
   1. 健康检查与系统元信息接口；
   2. 任务与模型注册表查询接口（同时返回 `assgts_1_shallow_face` 激活态与 `assgts_2_deep_vision` Phase 2 预留态）；
   3. SQLite 实验记录只读看板接口（运行列表筛选、单次运行详情含超参/收敛曲线/混淆矩阵/逐人指标、同 `comparison_group_id` 双引擎对比聚合视图）；
   4. 单张人脸图片上传实时推理接口（multipart 上传 -> 复用 `InferenceService` -> 返回 Top-K 置信度与 Base64 预处理预览图，带文件大小/格式校验与领域异常映射）；
   5. 为后续 `GD-2026-0003`（Phase 1C React/Vite 前端）配置可配置 CORS 与清晰、强类型的 Pydantic 响应模型与 OpenAPI 契约。

2. 为什么需要它（Background）
   - CEO 确定的项目目标为 **FastAPI + React/Vite + SQLite 全栈作品集展示平台**（CLI 训评入库 + Web 高质感展示与实时推理）。
   - Phase 1A（`GD-2026-0001`）已完成核心 ML 框架、NumPy/PyTorch 双引擎算法、SQLite 仓储与 `dnn` CLI，并已验收提交（`9100850`）。
   - 本单（Phase 1B）负责把底层服务与 SQLite 数据通过规范的 REST API 暴露出来，为第 3 棒前端展示台（`GD-2026-0003`）提供零返工的后端接口。

3. 当前行为与问题（Current Behavior / Problem）
   - 仓库当前处于 `main` 分支 `9100850d5ef2c7b034cb3a88e66cae4f3d0f0d34`（干净工作区，`29 passed`）。
   - `src/deep_neural_network/interfaces/` 目前仅有 `container.py` 与 `cli.py`，尚无 `interfaces/api/` 目录或任何 HTTP 接口实现。
   - `pyproject.toml` 尚未声明 `fastapi`、`uvicorn`、`python-multipart`、`httpx` 等 Web/API 测试依赖。

4. 期望行为（Expected Behavior）
   - **直接复用现有核心与组合根**：FastAPI 路由层位于 `src/deep_neural_network/interfaces/api/`，通过 `interfaces/container.py` 复用 `TaskRegistry`、`SqliteExperimentRepository`、`InferenceService` 等已有服务，不重复拼装基础设施依赖，不破坏现有四层单向架构（`tests/unit/test_architecture_boundaries.py` 必须持续通过）。
   - **完整只读看板 + 实时推理 API（`/api/v1/*`）**：
     - 支持查询任务列表与引擎元信息（含 Phase 2 扩展槽）；
     - 支持分页/过滤查询实验运行列表、单条运行完整详情（含 `training_history`、`confusion_matrix`、`per_class_metrics`）以及按 `comparison_group_id` 聚合的 NumPy vs PyTorch 对比数据；
     - 支持 `multipart/form-data` 上传单张图片指定 `run_id`（或默认最新可用运行）执行实时推理并返回 Top-K 与预处理预览图；
     - 领域异常（`DomainError` 子类：如记录不存在、图像损坏、产物哈希校验失败、参数越界）统一映射为结构化 JSON 错误响应与恰当的 HTTP 状态码（400/404/422/409 等），严禁裸露 500 堆栈。
   - **CLI / 启动入口**：支持通过 `uv run` 启动本地开发服务器（具体命令与环境变量配置由 Planner 锁定并登记至 `BuildAndTest.md`）。
   - **全量离线自动化测试**：使用 FastAPI `TestClient` / `httpx` 编写完整集成测试（不依赖外网），覆盖全部路由正常流与异常流，且现有 29 个 Phase 1A 测试 100% 回归通过。

5. 非目标（Non-goals）
   - 本单**不创建或编写任何 React/Vite 前端代码**（`frontend/**` 属后续第 3 棒 `GD-2026-0003`）。
   - 本单**不新增前端在线触发训练接口、后台异步任务队列、WebSocket 实时训练日志流或在线样本上传标注接口**（维持 CLI 训评入库 + Web 只读看板与实时推理边界）。
   - 本单**不修改 `domain/` 下的核心算法方程（反向传播、SVD-PCA、抽样不变量）**，亦不实装 Phase 2 作业 2 深层网络代码。
   - 本单**不引入 `opencv-python`、`torchvision`、`sqlalchemy` 或重型 ORM**（继续沿用已验证的 `SqliteExperimentRepository`）。
   - 未经 CEO 明确授权不执行 `git commit / merge / push / tag / reset`。

6. 已知约束（技术 / 性能 / 平台版本 / 必须保持不变的行为）
   - **基线与运行时（VERIFIED）**：Windows 11 x86_64、Python 3.13.9（`uv 0.11.19` 隔离 `.venv`）、SQLite 3.50.4（WAL + `foreign_keys=ON` + `contextlib.closing`）。
   - **新增依赖（Protected Change）**：本单需在 `pyproject.toml` / `uv.lock` 引入 FastAPI 最小依赖集（如 `fastapi`、`uvicorn`、`python-multipart` 及 dev 依赖 `httpx`），具体版本范围须由 Planner 在 Plan 中锁定并交 CEO 审批。
   - **架构与质量门禁**：必须持续保持 `ruff check`、`ruff format --check`、`mypy src tests`（strict）、`pytest -v` 全绿，`domain/` 与 `application/` 零反向依赖。
   - **协作模式（CEO 偏好）**：沿用 `GD-2026-0001 / Plan-v02` 的成功经验，鼓励 Planner 在 Plan 中直接给出核心 API Schema / 路由 / 异常映射基准代码，交由 Worker 落盘、补齐集成测试与门禁修缮。

7. 相关模块与文件（若已知，标注证据状态）
   - `AgentContext/Architecture.md`（VERIFIED）— Phase 1A 已回写的四层架构与组合根说明
   - `AgentContext/ModuleMap.md`（VERIFIED）— 全部 17 个已落地模块映射
   - `AgentContext/Dependencies.md`（VERIFIED）— 当前已批准依赖清单
   - `src/deep_neural_network/interfaces/container.py`（VERIFIED）— 唯一组合根
   - `src/deep_neural_network/application/inference_service.py`（VERIFIED）— 现有单图推理服务
   - `src/deep_neural_network/infra/sqlite_repo.py`（VERIFIED）— 现有 SQLite 仓储

8. 已观察到的错误与机器证据
   - 基线提交 `9100850d5ef2c7b034cb3a88e66cae4f3d0f0d34` 工作区干净；Phase 1A 验收时 `uv run pytest -v` 29/29 PASSED、`ruff` 与 `mypy` 0 error（证据：`AgentContext/Tasks/GD-2026-0001/Acceptance.md`）。

9. 验收方式（我如何判断完成）
   - 具体 V0–V5 门禁与 AC 列表由 Planner 在 `Plan-v01.md` 中定义，核心验收方向包括：
     1. 新增最小 Web 依赖在 `.venv` 中 `uv sync` 装配通过；
     2. `ruff check`、`ruff format --check`、`mypy src tests` 全绿，且 `test_architecture_boundaries.py` 持续通过；
     3. 新增 FastAPI 集成测试覆盖全部 `/api/v1/*` 路由（健康检查、任务/引擎列表、运行列表/详情、双引擎对比视图、图片上传实时推理、领域异常与非法文件拒绝、CORS 头）且全量 `pytest -v` 离线 100% PASS；
     4. 本地实启 FastAPI 服务实测端到端请求与 OpenAPI Schema 可访问。

10. 其他说明与不确定事项
    - 具体的 `/api/v1/*` 路由路径命名、分页参数、Pydantic DTO 字段设计、图片上传大小限制（如 5MB/10MB）、是否需要在 `sqlite_repo.py` 或 `container.py` 增加少量只读查询辅助方法，均交由 **Planner（Gemini 4 Carbon）** 在 `Plan-v01.md` 中设计与锁定。
    - 提醒后续 Worker：在 `ExecutionReport` 的 `Planned Writes` 中逐行写出显式路径（避免花括号简写），以消除 `validate --for watchdog` 的未计划路径告警。
