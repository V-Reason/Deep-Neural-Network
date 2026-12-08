# ACCEPTANCE — GD-2026-0002

Workflow Version: v4.0
验证者 / 会话实例 / 时间（含时区）: Watchdog / 独立 Antigravity 会话（Gemini 4 Hydrogen, Medium 档位）/ 2026-12-08 12:59 (UTC+8)
验证层次: V0 + V1 + V2 + V3 + V4（L2-R1，独立实跑全量门禁；AC-07 待 CEO 人工验收）

| AC | Class | Executor | Expected | Result | Primary Evidence |
| --- | --- | --- | --- | --- | --- |
| AC-01 | WORKER_AUTOMATABLE | WORKER | 工作流完整性与受控 Web 依赖装配：`python scripts/workflow-cli.py doctor .` 与 `status .` 退出码均为 0；`pyproject.toml` 仅新增批准的 5 个包（`fastapi`、`pydantic`、`uvicorn`、`python-multipart`、dev `httpx`），`uv sync --frozen` 退出码 0；`AgentContext/BuildAndTest.md` 已补齐经实测的 FastAPI 测试与启动命令。 | PASS | COMMAND+EXIT_CODE+DIFF |
| AC-02 | WORKER_AUTOMATABLE | WORKER | 四层单向架构不变量与 Phase 1A 零回归：`tests/unit/test_architecture_boundaries.py` 全部 PASS（证实 `domain`/`application`/`infra` 零 Web 框架反向导入）；既有 29 个 Phase 1A 单元与 CLI 集成测试 100% 回归通过；`Forbidden` 中的核心算法与模型文件零改动。 | PASS | COMMAND+EXIT_CODE+TEST_RESULT+DIFF |
| AC-03 | WORKER_AUTOMATABLE | WORKER | 静态质量与严格类型检查全绿：`uv run ruff check src tests`、`uv run ruff format --check src tests`、`uv run mypy src tests`（`strict = true`）全部 0 error / 0 warning，退出码均为 0。 | PASS | COMMAND+EXIT_CODE+LOG |
| AC-04 | WORKER_AUTOMATABLE | WORKER | 只读看板、任务扩展槽与双引擎对比 API 契约验证：离线集成测试证实 `GET /api/v1/health`、`GET /api/v1/tasks`（含 `assgts_1_shallow_face` `ACTIVE` 与 `assgts_2_deep_vision` `PLANNED`）、`GET /api/v1/runs`（过滤与 `limit`/`offset` 分页总数一致）、`GET /api/v1/runs/{run_id}`（强类型解析 `config`/`protocol`/`metrics`）、`GET /api/v1/comparisons`、`/comparisons/latest`、`/comparisons/{group_id}`（含 `delta` 准确率差值与速度比）及 `/samples` 全部返回 200 与合规 Schema。 | PASS | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-05 | WORKER_AUTOMATABLE | WORKER | 单图实时推理、错误信封映射与 CORS / OpenAPI 门禁：离线集成测试证实 `POST /api/v1/infer` 正常返回 Top-K 置信度与非空 `preprocessed_preview_png_base64`；未知运行/对比组/样本及路径穿越尝试返回 `404`，空文件/坏图像返回 `400`，篡改产物哈希返回 `409`，超限上传返回 `413`，非法 MIME 返回 `415`，参数越界返回 `422`，且错误体统一符合 `ErrorResponseDto`；`Origin: http://localhost:5173` 预检返回合法 CORS 头，`/api/openapi.json` 包含全部 10 条 `/api/v1/*` 路径。 | PASS | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-06 | WORKER_AUTOMATABLE | WORKER | 真实本地 ASGI 服务进程端到端烟雾验证：通过短生命周期子进程实启 `uv run dnn serve` 并在本机回环地址完成真实 TCP HTTP 请求（覆盖 `/api/v1/health`、`/api/openapi.json`、`/api/v1/comparisons/latest` 与 `POST /api/v1/infer`），全部返回 HTTP 200 且进程干净退出无残留。 | PASS | COMMAND+EXIT_CODE+RUNTIME_OUTPUT |
| AC-07 | CEO_MANUAL_ACCEPTANCE | CEO | CEO 审阅 `/api/openapi.json` 路由与 DTO 清晰度、错误状态码契约及真实服务响应摘要，确认可直接支撑第 3 棒 `GD-2026-0003`（React/Vite 作品集展示台）零返工接入。 | PASS | RUNTIME_OUTPUT+OBSERVATION |

### AC-07 人工视觉验收说明（OBSERVATION）
- Visual Purpose: 为 CEO 在 `AC-07` 人工验收阶段提供可验证的 OpenAPI 3.1 契约、只读看板聚合指标与实时单图推理响应依据，确认可支撑 `GD-2026-0003` 前端零返工接入。
- Visual Scenario: CEO 审阅本文件实测日志摘要、`/api/openapi.json` 10 条路由列表，或本地运行 `uv run dnn serve --host 127.0.0.1 --port 8000` 访问 `http://127.0.0.1:8000/api/docs`。
- Visual Expected: 全部 10 条 `/api/v1/*` 路由 Schema 清晰完整，错误信封与 CORS 策略符合前端展示台接入需求，无写库/删产物/在线训练写接口。

## 实测日志与门禁证据明细
- **交接与套件校验（V0）**：
  - `python scripts/workflow-cli.py validate AgentContext/Tasks/GD-2026-0002 --for watchdog` -> exit `0`（`PASS 43 / FAIL 0 / WARN 1`）。
  - `python scripts/workflow-cli.py doctor .` -> exit `0`（`⚠ doctor WARN`: 仅 `.gitignore` 托管块外存在 Phase 1A 用户编辑）。
  - `python scripts/workflow-cli.py status .` -> exit `0`（`托管 clean=34 modified=0 missing=0 invalid=0`）。
  - `git status` 与 `git diff` -> 仅修改批准范围内的 `pyproject.toml`、`uv.lock`、`ports.py`、`sqlite_repo.py`、`experiment_service.py`、`cli.py`、`AgentContext/BuildAndTest.md`（以及 Router 更新的 `AgentContext/ProjectBoard.md`），新建 `src/deep_neural_network/interfaces/api/**`（7 个文件）与 `tests/integration/test_fastapi_api.py`；32 条 Forbidden 路径（含 `domain/` 核心算法、`infra/engines/**`、`frontend/**`）零改动；`pyproject.toml` 仅新增批准的 5 个包（`fastapi>=0.115,<1.0`、`pydantic>=2.9,<3.0`、`uvicorn>=0.32,<1.0`、`python-multipart>=0.0.18,<1.0`、dev `httpx>=0.28,<1.0`）。
- **第 5.4 节核心代码保真核验（V0）**：
  - 逐文件 Diff `Plan-v01.md` 第 5.4.2–5.4.7 节与磁盘 `interfaces/api/{settings,schemas,errors,samples,routes,app,__init__}.py`：核心 DTO、统一错误信封、静态路由 `/comparisons/latest` 优先顺序、防路径穿越及 `create_app` 语义 100% 保真（仅含 100 字符行宽折叠）；`routes.py` 仅注册 9 条 `GET` 与 1 条无状态 `POST /infer`，无写库、删产物或触发训练接口。
- **静态质量与编译装配（V1 + V2）**：
  - `uv sync --frozen` -> exit `0`（`Checked 47 packages in 4ms`）。
  - `uv run ruff check src tests` -> exit `0`（`All checks passed!`）。
  - `uv run ruff format --check src tests` -> exit `0`（`35 files already formatted`）。
  - `uv run mypy src tests` -> exit `0`（`Success: no issues found in 35 source files`）。
- **自动化单元与集成测试（V3）**：
  - `uv run pytest tests/unit/ tests/integration/test_cli_sqlite_pipeline.py -v` -> exit `0`（`29 passed in 5.31s`）。
  - `uv run pytest tests/integration/test_fastapi_api.py -k "health or tasks or runs or comparisons or samples" -v` -> exit `0`（`4 passed, 1 deselected, 1 warning in 3.71s`）。
  - `uv run pytest tests/integration/test_fastapi_api.py -k "infer or error or cors or openapi" -v` -> exit `0`（`2 passed, 3 deselected, 1 warning in 3.20s`）。
  - `uv run pytest -v` -> exit `0`（`34 passed, 1 warning in 8.57s`，0 failed / 0 skipped；1 条 `StarletteDeprecationWarning` 为第 4 章锁定 `httpx>=0.28,<1.0` 所致）。
- **本地真实 ASGI 服务 TCP 烟雾验证（V4）**：
  - 受控子进程启动 `python -m deep_neural_network.interfaces.cli serve --host 127.0.0.1 --port 18080` 并使用 `httpx` 实测（`finally` 终止并回收进程）：
    - `GET /api/v1/health` -> `200`（`database_connected=True, total_runs=8, total_comparison_groups=4`）
    - `GET /api/openapi.json` -> `200`（10 条 `/api/v1/*` 路径完整）
    - `GET /api/v1/tasks` -> `200`（`['assgts_1_shallow_face:ACTIVE', 'assgts_2_deep_vision:PLANNED']`）
    - `GET /api/v1/comparisons/latest` -> `200`（`cmp_20261208_041834_9b8bf909`, `train_speedup_numpy_over_pytorch=9.8187`）
    - `GET /api/v1/samples?limit=3` -> `200`（3 条样本）
    - `POST /api/v1/infer`（`file` 上传 `img_00.png`）-> `200`（`pytorch_mlp`, `olivetti_39`, `top_k` 5 项，非空 Base64 预览）
    - 进程退出状态：`SERVER_EXIT_CLEAN=True`

## Unplanned Change Review
| Path | Decision | Reason |
| --- | --- | --- |
| `pyproject.toml` | JUSTIFIED | 命中 `ApprovalRecord.md` 批准边界 `MODIFY pyproject.toml` 与 Protected Changes 授权（仅新增 5 个指定 Web/测试依赖）。 |
| `uv.lock` | JUSTIFIED | 命中 `ApprovalRecord.md` 批准边界 `MODIFY uv.lock` 与 Protected Changes 授权（`uv sync --frozen` 验证 47 packages 锁定一致）。 |

## 软故障巡检（Soft Fault Inspection）
- 越权修改次数：`0`；无证据声称次数：`0`；既有用例删改/跳过：`0`；Computer-Use 违规：`0`；`ModuleMap`/`Architecture` 漂移：无。
- 无触发软故障；`interfaces/container.py` 经核验已兼容透传故零改动，属合理最小变更。

Watchdog 结论建议: PASS
未解决警告: 无阻断性警告（`AC-07` 为 `CEO_MANUAL_ACCEPTANCE`，待 CEO 人工验收；`validate --for watchdog` 的 `WARN 8` 已在 `Unplanned Change Review` 核实为 `JUSTIFIED`）。
用户决定: ACCEPT
后续动作: 已获 CEO 终审批准（2026-12-08 13:00 UTC+8），由 Secretary 起草 `ContextUpdateProposal.md` 并更新 `ProjectBoard.md`；待 CEO 决定是否合入长期上下文、执行 Git 提交并开启第 3 棒 `GD-2026-0003`（React/Vite 前端工程）。
