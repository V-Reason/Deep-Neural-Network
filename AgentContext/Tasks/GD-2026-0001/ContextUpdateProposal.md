# CONTEXT UPDATE PROPOSAL — GD-2026-0001（Secretary 起草）

> 本提案由 Secretary 依据 `ApprovalRecord.md`、`ExecutionReport-A01.md`、`Acceptance.md` 及实际工作区变更起草；未经 CEO 审阅合入，不直接修改长期上下文正文。

Task ID: GD-2026-0001 / Source Plan Version: v02 / Source Execution Report: ExecutionReport-A01.md
Status: APPLIED
合入记录（用户填写）: USER_APPROVED 2026-12-08 12:26 (UTC+8) → APPLIED 2026-12-08 12:27 (UTC+8)

## 1. Facts Newly Verified
- **VERIFIED**（核心框架与双引擎代码落地）：`src/deep_neural_network/` 四层单向架构（`domain`、`application`、`infra`、`interfaces`）已完整落地并通过 AST 边界测试（证据：`uv run pytest tests/unit/test_architecture_boundaries.py -v` 5/5 PASSED）。
- **VERIFIED**（静态质量与测试全绿）：`uv run ruff check src tests`、`uv run ruff format --check src tests`、`uv run mypy src tests`、`uv run pytest -v`（29/29 PASSED in 5.50s）均由独立 Watchdog 实跑通过（证据：`Acceptance.md` AC-03、AC-07）。
- **VERIFIED**（双引擎同基准实跑与 SQLite 入库）：`uv run dnn compare` 在离线目录（`probe_accuracy=0.9167`）与 Olivetti 标准库（`probe_accuracy=1.0000`）均成功跑通并写入 `data/experiments.sqlite3`，`uv run dnn infer` 正常输出 Top-K 与 Base64 预处理预览（证据：`Acceptance.md` AC-06）。
- **VERIFIED**（Phase 2 扩展槽就位）：`uv run dnn tasks --format json` 返回 `assgts_1_shallow_face`（`ACTIVE`）与 `assgts_2_deep_vision`（`PLANNED`）（证据：`Acceptance.md` AC-02）。

## 2. Architecture Changes
- `src/deep_neural_network/domain/`：无 -> 落地 `errors.py`、`models.py`、`ports.py`、`preprocessing.py`（无泄漏 Z-score + 符号对齐 SVD-PCA）、`numpy_mlp_core.py`（纯手写前向/解析反向传播/有限差分校验/Adam & SGD）。
- `src/deep_neural_network/application/`：无 -> 落地 `sampling.py`（作业 1 随机抽样 10–15/5–10 协议）、`experiment_service.py`（单模型与双引擎配对对比编排）、`inference_service.py`（SHA-256 强校验与 Top-K 推理）。
- `src/deep_neural_network/infra/`：无 -> 落地 `registry.py`、`engines/{numpy_shallow,pytorch_shallow}.py`、`datasets.py`（Olivetti 缓存 + 本地目录双模）、`artifact_store.py`、`sqlite_repo.py`（WAL + `foreign_keys=ON` + `contextlib.closing`）。
- `src/deep_neural_network/interfaces/`：无 -> 落地 `container.py`（组合根）与 `cli.py`（`dnn` CLI）。

## 3. Dependency Changes
- Python 运行环境：`requires-python = ">=3.12,<3.14"`，由 `uv` 锁定 `.python-version`（`3.13.9`）与 `uv.lock`（30 packages）。
- 运行时依赖：`numpy>=2.1,<3.0`、`pillow>=11.0,<13.0`、`scikit-learn>=1.6,<2.0`、`torch>=2.6,<3.0`。
- 开发依赖：`pytest>=8.3,<10.0`、`ruff>=0.9,<1.0`、`mypy>=1.14,<2.0`。

## 4. Known Issues
- 无新增阻断性缺陷。
- **OBSERVED**（流程改进项，已记录至 `agent-workflow-kit/docs/PendingUpdates.md`）：Worker 在 `ExecutionReport` 的 `Planned Writes` 中使用花括号简写会触发 `validate` 的未计划路径误报，后续应改为逐行显式路径。

## 5. Docs To Update
| 文件 | 章节 | 拟变更内容 |
| --- | --- | --- |
| `AgentContext/ProjectOverview.md` | 概览表 / 目标 / Non-goals | 将 `<待填写>` 更新为 Phase 1A 已验证技术栈（Python 3.13.9 / uv / NumPy / PyTorch / SQLite）与两阶段路线图 |
| `AgentContext/Architecture.md` | 分层架构 | 记录四层单向依赖（`interfaces -> application -> domain`、`infra -> application/domain`）及 Phase 2 扩展槽契约 |
| `AgentContext/ModuleMap.md` | 模块映射 | 登记 `src/deep_neural_network/{domain,application,infra,interfaces}` 与 `tests/` 各模块职责 |
| `AgentContext/Dependencies.md` | 依赖清单 | 同步 `pyproject.toml` 锁定的运行时与开发依赖及禁止引入项（`cv2`、`torchvision`） |
| `AgentContext/DecisionLog.md` | ADR 表 | 登记 Phase 1 三棒拆分（`GD-2026-0001/0002/0003`）、Olivetti+directory 双模、NumPy+PyTorch 双实现与安全序列化决策 |
| `AgentContext/Metrics.md` | 任务指标 | 登记 `GD-2026-0001` 一次通过（A01 PASS、29/29 测试、0 越权、0 软故障） |

## 6. Stale To Mark
- `AgentContext/ProjectOverview.md`、`Architecture.md`、`ModuleMap.md`、`Dependencies.md` 中原有的 `<待填写>` 种子占位内容已过时（`STALE`），建议在 CEO 审阅后合入本提案内容。

---
合入记录（用户填写）: USER_APPROVED <时间> → APPLIED <时间>
