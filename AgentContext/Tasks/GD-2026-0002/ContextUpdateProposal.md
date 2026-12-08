# CONTEXT UPDATE PROPOSAL — GD-2026-0002（Secretary 起草）

> 本提案由 Secretary 依据 `ApprovalRecord.md`、`ExecutionReport-A01.md`、`Acceptance.md` 及实际工作区变更起草；未经 CEO 审阅合入，不直接修改长期上下文正文。

Task ID: GD-2026-0002 / Source Plan Version: v01 / Source Execution Report: ExecutionReport-A01.md
Status: APPLIED
合入记录（用户填写）: USER_APPROVED 2026-12-08 13:10 (UTC+8) → APPLIED 2026-12-08 13:11 (UTC+8)

## 1. Facts Newly Verified
- **VERIFIED**（FastAPI `/api/v1/*` 只读看板与实时单图推理后端落地）：`src/deep_neural_network/interfaces/api/`（7 个模块：`__init__`、`settings`、`schemas`、`errors`、`samples`、`routes`、`app`）已完整落地，暴露 9 条 `GET` 与 1 条无状态 `POST /api/v1/infer` 路由，`/api/openapi.json` 包含全部 10 条路径（证据：`Acceptance.md` AC-04、AC-05、AC-06）。
- **VERIFIED**（四层单向依赖与 Phase 1A 零回归）：`uv run pytest -v` 34/34 PASSED（含既有 29 个 Phase 1A 测试 + 5 组 Phase 1B FastAPI 离线集成测试），`ruff check` / `ruff format --check` / `mypy src tests` 全绿（证据：`Acceptance.md` AC-02、AC-03）。
- **VERIFIED**（本地真实 ASGI 服务烟雾验证）：`dnn serve` 实启并完成真实 TCP HTTP 请求（`/api/v1/health`、`/api/openapi.json`、`/api/v1/tasks`、`/api/v1/comparisons/latest`、`/api/v1/samples`、`POST /api/v1/infer` 全部 HTTP 200，进程干净退出）（证据：`Acceptance.md` AC-06）。

## 2. Architecture Changes
- `src/deep_neural_network/interfaces/api/`：无 -> 落地 FastAPI 协议层（强类型 Pydantic DTO、统一错误信封 `ErrorResponseDto`、Vite 前端 CORS 白名单、防路径穿越样本图只读接口、`POST /api/v1/infer` 5MB 硬限上传）。
- `src/deep_neural_network/domain/ports.py`、`infra/sqlite_repo.py`、`application/experiment_service.py`：增量向后兼容补充只读分页计数（`offset`、`dataset_source`、`count_runs`）与对比组聚合查询（`list_comparison_groups`、`count_comparison_groups`）。
- `src/deep_neural_network/interfaces/cli.py`：新增 `dnn serve` 启动子命令。

## 3. Dependency Changes
- 运行时依赖新增（Protected Change 已批准）：`fastapi>=0.115,<1.0`、`pydantic>=2.9,<3.0`、`uvicorn>=0.32,<1.0`、`python-multipart>=0.0.18,<1.0`。
- 开发依赖新增（Protected Change 已批准）：`httpx>=0.28,<1.0`；`uv.lock` 锁定 47 packages。

## 4. Known Issues
- 无阻断性问题。
- **OBSERVED**：`pytest` 运行 FastAPI `TestClient` 时存在 1 条上游 `StarletteDeprecationWarning`（由锁定 `httpx>=0.28,<1.0` 触发），不影响功能与门禁。

## 5. Docs To Update
| 文件 | 章节 | 拟变更内容 |
| --- | --- | --- |
| `AgentContext/ProjectOverview.md` | 概览表 / 目标 | 将 Phase 1B (`GD-2026-0002`) 标记为 `ACCEPTED`，技术栈更新为含 FastAPI `/api/v1/*` |
| `AgentContext/Architecture.md` | 分层与依赖 / 数据流 | 补充 `interfaces/api/` 协议层（只读看板 + 实时推理 + 统一错误信封 + CORS）与 `dnn serve` 入口 |
| `AgentContext/ModuleMap.md` | 模块映射 | 登记 `src/deep_neural_network/interfaces/api/**` 与 `tests/integration/test_fastapi_api.py`（34 passed） |
| `AgentContext/Dependencies.md` | 依赖清单 | 补充已批准的 5 个 Web/测试依赖（`fastapi`、`pydantic`、`uvicorn`、`python-multipart`、dev `httpx`） |
| `AgentContext/DecisionLog.md` | ADR 表 | 登记 ADR-005：FastAPI 只读看板 + 无状态单图推理 `/api/v1/*` 与统一错误信封/OpenAPI 契约 |
| `AgentContext/Metrics.md` | 任务指标 | 登记 `GD-2026-0002` 一次批准、Worker 首过、0 越权、34/34 测试全绿 |

## 6. Stale To Mark
- `AgentContext/ProjectOverview.md` 与 `Architecture.md` 中对 `GD-2026-0002` 标注为“待规划 / 后续”的表述已过时（`STALE`），合入后同步更新。

---
合入记录（用户填写）: USER_APPROVED <时间> → APPLIED <时间>
