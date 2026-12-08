# ACCEPTANCE — GD-2026-0001

Workflow Version: v4.0
验证者 / 会话实例 / 时间（含时区）: Watchdog / 独立 Antigravity 会话（Gemini 4 Hydrogen, Medium 档位）/ 2026-12-08 12:19 (UTC+8)
验证层次: V0 + V1 + V2 + V3 + V4（L2-R1，独立实跑全量门禁；AC-08 已获 CEO 终审通过）

| AC | Class | Executor | Expected | Result | Primary Evidence |
| --- | --- | --- | --- | --- | --- |
| AC-01 | WORKER_AUTOMATABLE | WORKER | 工作流套件与基线完整性门禁：`doctor .` 与 `status .` 退出码均为 0（`.gitignore` 托管块无漂移）；`AgentContext/RoleModelPolicy.md` 的 SHA-256 严格等于 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`；`AgentContext/BuildAndTest.md` 已完整登记经实测的 `uv` 静态检查、测试与 CLI 命令。 | PASS | COMMAND+EXIT_CODE+HASH+DIFF |
| AC-02 | WORKER_AUTOMATABLE | WORKER | 核心基准代码落地、四层单向依赖与 Phase 2 扩展槽：`uv sync` 在项目 `.venv`（Python 3.13.9）成功装配且无越界依赖；第 5.4 节 8 个核心模块完整落地并通过 AST 架构边界测试（`domain` 零 I/O 与外部框架导入、`application` 零 `infra`/`interfaces` 导入）；`uv run dnn tasks --format json` 退出码 0 且同时返回 `assgts_1_shallow_face`（`ACTIVE`）与 `assgts_2_deep_vision`（`PLANNED`）。 | PASS | COMMAND+EXIT_CODE+TEST_RESULT+RUNTIME_OUTPUT |
| AC-03 | WORKER_AUTOMATABLE | WORKER | 静态质量与严格类型检查全绿：`uv run ruff check src tests`、`uv run ruff format --check src tests`、`uv run mypy src tests` 全部 0 error / 0 warning，退出码均为 0。 | PASS | COMMAND+EXIT_CODE+LOG |
| AC-04 | WORKER_AUTOMATABLE | WORKER | 手写 NumPy 浅层网络解析反向传播与零泄漏特征工程验证：调用 `numerical_gradient_check` 在 `relu`、`tanh`、`sigmoid` 三种激活函数及 L2 正则下解析梯度与中心有限差分数值梯度的相对误差全部 `< 1e-6`；`FeaturePreprocessor` 仅在训练集拟合并支持 `allow_pickle=False` 的 `.npz` 无损往返加载（最大绝对误差 `< 1e-6`）。 | PASS | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-05 | WORKER_AUTOMATABLE | WORKER | 作业 1 随机抽样协议与标准/离线双数据源契约：`sample_assignment1_split` 严格执行“随机抽 10-15 人建样本库、从样本库随机抽 5-10 人构建留出 Probe 测试集且训练/测试样本零重叠”，相同 `seed` 两次运行 100% 一致；支持 `olivetti` 标准库与 `directory` 离线本地目录切换，对人数 `< 10`、越界参数或损坏图像抛出明确领域错误并以非零退出码拒绝。 | PASS | COMMAND+EXIT_CODE+TEST_RESULT+RUNTIME_OUTPUT |
| AC-06 | WORKER_AUTOMATABLE | WORKER | NumPy vs PyTorch 同基准配对训评、SQLite 持久化与单图 CLI 推理闭环：`uv run dnn compare` 在同一 `seed`、同一抽样划分与预处理器下完成 `numpy_mlp` 与 `pytorch_mlp` 训练评测；SQLite `experiment_runs` 表持久化共享 `comparison_group_id` 的两条完整记录；`uv run dnn infer --format json` 使用 `.npz` 与 `.pt`（`weights_only=True`）输出合法 Top-K 置信度与 Base64 预处理预览图。 | PASS | COMMAND+EXIT_CODE+RUNTIME_OUTPUT+HASH |
| AC-07 | WORKER_AUTOMATABLE | WORKER | 全量离线自动化测试套件门禁：在无外网依赖条件下执行 `uv run pytest -v` 全部通过（0 failed，覆盖 AST 架构边界、梯度校验、抽样不变量、双引擎收敛与产物篡改拒绝、CLI+SQLite 集成闭环，且 Windows 下无 SQLite 文件锁残留）。 | PASS | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-08 | CEO_MANUAL_ACCEPTANCE | CEO | CEO 审阅核心框架落地代码质量、`uv run dnn runs --format table` 双引擎对比输出及为 `GD-2026-0002` / `GD-2026-0003` 预留的服务与数据契约，确认满足作品集标准与作业 1 实验要求。 | PASS | RUNTIME_OUTPUT+OBSERVATION |

## 实测证据明细（Watchdog 原文保留）
- **AC-01**：`python scripts/workflow-cli.py validate AgentContext/Tasks/GD-2026-0001 --for watchdog` exit 0（PASS 43 / FAIL 0 / WARN 1）；`doctor .` exit 0（仅提示 `.gitignore` 托管块外编辑）；`status .` exit 0（`clean=34 modified=0 missing=0 invalid=0`）；`Get-FileHash AgentContext/RoleModelPolicy.md` = `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`；`git diff` 确认 `AgentContext/BuildAndTest.md` 已登记全量门禁。
- **AC-02**：`uv sync --frozen` exit 0（`Checked 30 packages in 2ms`）；逐文件 Diff 核对第 5.4.1–5.4.8 节全部 10 个核心模块，数学公式、契约字段与不变量 100% 保真；`uv run pytest tests/unit/test_architecture_boundaries.py -v` exit 0（5/5 PASSED）；`uv run dnn tasks --format json` exit 0，返回 `assgts_1_shallow_face` (`ACTIVE`) 与 `assgts_2_deep_vision` (`PLANNED`)。
- **AC-03**：`uv run ruff check src tests` exit 0（`All checks passed!`）；`uv run ruff format --check src tests` exit 0（`27 files already formatted`）；`uv run mypy src tests` exit 0（`Success: no issues found in 27 source files`）。
- **AC-04**：`tests/unit/test_numpy_and_pytorch_engines.py` 9/9 PASSED（覆盖 `relu`/`tanh`/`sigmoid` × `0.0/0.01` 有限差分断言 `< 1e-6` 及安全序列化/防篡改）；`test_preprocessor_zero_leakage_and_npz_roundtrip`（`pca`/`raw_zscore`）PASSED。
- **AC-05**：`tests/unit/test_preprocessing_and_sampling.py` 13/13 PASSED 及 `test_olivetti_local_npz_import_and_cli_domain_error_exit_code` PASSED。
- **AC-06**：`export-offline-sample` exit 0；`compare --dataset-source directory` exit 0（`cmp_20261208_041828_cc1fdf11`，双引擎 `probe_accuracy=0.9167`, `macro_f1=0.9321`）；`compare --dataset-source olivetti` exit 0（`cmp_20261208_041834_9b8bf909`，双引擎 `probe_accuracy=1.0000`, `macro_f1=1.0000`）；`infer --top-k 5 --format json` exit 0（返回 5 项 `top_k` 与非空 PNG Base64）；`runs --format table` exit 0。
- **AC-07**：`uv run pytest -v` exit 0，`29 passed in 5.50s`，0 failed / 0 skipped / 0 xfail，Windows 临时目录清理正常无 `WinError 32`。
- **AC-08**：CEO 于 `2026-12-08 12:20 (UTC+8)` 确认通过并指示批准验收。
  - Visual Purpose: 确认核心框架落地代码质量、双引擎对比表格输出与 Phase 1B/1C 预留契约符合作品集标准与作业 1 要求。
  - Visual Scenario: CLI 终端运行 `uv run dnn runs --format table` 与源码审阅（Phase 1A 无 GUI）。
  - Visual Expected: 双引擎对比指标清晰可读、源码分层整洁、无越界与格式缺陷。

## Unplanned Change Review
| Path | Decision | Reason |
| --- | --- | --- |
| `AgentContext/RoleModelPolicy.md` | JUSTIFIED | CEO 预置未跟踪策略文件（SHA-256 精确匹配基线，零改动）。 |
| `.gitignore` | JUSTIFIED | 命中批准边界 `MODIFY .gitignore`（仅在托管块外追加忽略规则；ExecutionReport 花括号展开差异）。 |
| `.python-version` | JUSTIFIED | 命中批准边界 `CREATE .python-version`（ExecutionReport 列表展开差异）。 |
| `pyproject.toml` | JUSTIFIED | 命中批准边界 `CREATE pyproject.toml`（ExecutionReport 列表展开差异）。 |
| `uv.lock` | JUSTIFIED | 命中批准边界 `CREATE uv.lock`（ExecutionReport 列表展开差异）。 |
| `src/deep_neural_network/application/__init__.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/application/experiment_service.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/application/inference_service.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/application/sampling.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/domain/__init__.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/domain/errors.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/domain/models.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/domain/numpy_mlp_core.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/domain/ports.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/domain/preprocessing.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/infra/__init__.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/infra/artifact_store.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/infra/datasets.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/infra/engines/__init__.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/infra/engines/numpy_shallow.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/infra/engines/pytorch_shallow.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/infra/registry.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/infra/sqlite_repo.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/interfaces/__init__.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/interfaces/cli.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `src/deep_neural_network/interfaces/container.py` | JUSTIFIED | 命中批准边界 `CREATE src/deep_neural_network/**`（ExecutionReport 使用花括号简写）。 |
| `tests/conftest.py` | JUSTIFIED | 命中批准边界 `CREATE tests/**`（ExecutionReport 使用花括号简写）。 |
| `tests/integration/test_cli_sqlite_pipeline.py` | JUSTIFIED | 命中批准边界 `CREATE tests/**`（ExecutionReport 使用花括号简写）。 |
| `tests/unit/test_architecture_boundaries.py` | JUSTIFIED | 命中批准边界 `CREATE tests/**`（ExecutionReport 使用花括号简写）。 |
| `tests/unit/test_numpy_and_pytorch_engines.py` | JUSTIFIED | 命中批准边界 `CREATE tests/**`（ExecutionReport 使用花括号简写）。 |
| `tests/unit/test_preprocessing_and_sampling.py` | JUSTIFIED | 命中批准边界 `CREATE tests/**`（ExecutionReport 使用花括号简写）。 |

## V0–V5 门禁与范围核查摘要
- **V0（方案与边界）**：全部修改与新增文件严格命中 `ApprovalRecord.md` 批准边界，`Forbidden` 零触碰，Computer-Use 为 `NONE`。
- **V1（静态检查）**：`ruff check`、`ruff format --check`、`mypy --strict` 全部 exit 0。
- **V2（环境装配）**：`uv sync --frozen` exit 0（30 packages）。
- **V3（自动化测试）**：`uv run pytest -v` 29/29 PASSED（5.50s）。
- **V4（CLI 端到端实跑）**：`dnn tasks`、`dnn export-offline-sample`、`dnn compare`（`directory` 与 `olivetti`）、`dnn infer`、`dnn runs` 全部 exit 0 且指标达标。
- **V5（性能观测）**：Olivetti 对比实测 `numpy_mlp` 训练 `173.3 ms`，`pytorch_mlp` 训练 `1701.7 ms`（CPU），Windows 下 SQLite 句柄即时释放。

## 软故障巡检（Soft Fault Inspection）
- 越权修改次数：`0`；无证据声称次数：`0`；既有用例删改/跳过：`0`；Computer-Use 违规：`0`；`ModuleMap`/`Architecture` 漂移：无。
- 轻微流程提示：后续 Worker 在 `ExecutionReport` 的 `Planned Writes` 中应逐行写显式路径，避免花括号简写触发 `validate` 的未计划路径误报。

Watchdog 结论建议: PASS
未解决警告: 无阻断性警告。
用户决定: ACCEPT
后续动作: 已获 CEO 终审批准（2026-12-08 12:20 UTC+8），由 Secretary 起草 `ContextUpdateProposal.md` 并更新 `ProjectBoard.md`；待 CEO 决定是否执行 Git 提交并启动 `GD-2026-0002`（Phase 1B FastAPI 后端）。
