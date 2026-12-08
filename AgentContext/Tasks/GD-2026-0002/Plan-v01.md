# AI ENGINEERING TASK SPECIFICATION — GD-2026-0002 (Plan-v01)

## 0. Metadata
- Task ID: GD-2026-0002
- Plan Version: v01
- Status: APPROVED
- Workflow Version: v4.0
- Project Profile: core@4.0.0 + generic@4.0.0
- Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
- Task Level: L2
- Risk Level: R1
- Project / Engine / Platform: Deep-Neural-Network / Python 3.13.9 (uv 0.11.19) + FastAPI + SQLite 3.50.4 (builtin) / Windows 11 x86_64
- Branch / Base Commit: main / 9100850d5ef2c7b034cb3a88e66cae4f3d0f0d34
- Planner: Gemini 4 Carbon + Agent 模式 + high 档位
- Worker: Gemini 4 Hydrogen + Agent 模式 + medium 档位
- Watchdog: 独立 Antigravity 会话 + Gemini 4 Hydrogen + medium 档位
- Context: 00-ContextManifest.md (commit 9100850d5ef2c7b034cb3a88e66cae4f3d0f0d34)
- Computer-Use Authorization: NONE
- Execution Attempt Cap: A01-A03
- Created At: 2026-12-08 12:34 (UTC+8)

## 1. Objective
作为项目 **Phase 1 全栈计划的第 2 棒里程碑（Phase 1B：FastAPI 只读实验看板与实时单图推理后端）**，在已验收的 Phase 1A 核心底座（commit `9100850d5ef2c7b034cb3a88e66cae4f3d0f0d34`）之上，依据本计划 **第 5.4 节锁定的 FastAPI 核心基准代码** 落地 `/api/v1/*` Web 协议层、CLI 服务启动入口与全量离线 API 集成测试：

1. **最小 Web/测试依赖受控装配（Protected Change）**：在 `pyproject.toml` 与项目 `.venv`（Python 3.13.9）中受控引入 `fastapi>=0.115,<1.0`、`pydantic>=2.9,<3.0`、`uvicorn>=0.32,<1.0`、`python-multipart>=0.0.18,<1.0` 及开发依赖 `httpx>=0.28,<1.0`，保持零重型 ORM、零 OpenCV、零全局污染。
2. **复用唯一组合根与只读分页增强**：保持 `interfaces -> application -> domain` 单向依赖（`tests/unit/test_architecture_boundaries.py` 持续通过）；在 `SqliteExperimentRepository` / `ExperimentRepository` / `ExperimentService` 增量补充向后兼容的只读分页计数（`offset`、`dataset_source`、`count_runs`）与对比组聚合查询（`list_comparison_groups`、`count_comparison_groups`），FastAPI 应用通过 `interfaces/container.py` 注入服务。
3. **完整 `/api/v1/*` 只读实验看板与实时推理 REST 契约（面向 GD-2026-0003 前端零返工）**：
   - `GET /api/v1/health`：服务状态、版本、当前阶段、SQLite 连通性、总运行数与对比组总数；
   - `GET /api/v1/tasks`：返回 `assgts_1_shallow_face`（`ACTIVE`）与 `assgts_2_deep_vision`（`PLANNED` Phase 2 扩展槽）及各任务已入库实验数；
   - `GET /api/v1/runs` 与 `GET /api/v1/runs/{run_id}`：支持按 `task_id`、`engine`、`dataset_source`、`comparison_group_id` 过滤与 `limit`/`offset` 分页的轻量摘要列表，以及将 `config_json`、`protocol_json`、`metrics_json` 解析为强类型嵌套 Pydantic DTO 的单次运行完整详情（含收敛曲线、混淆矩阵、逐人指标）；
   - `GET /api/v1/comparisons`、`GET /api/v1/comparisons/latest`、`GET /api/v1/comparisons/{comparison_group_id}`：按 `comparison_group_id` 聚合 `numpy_mlp` 与 `pytorch_mlp` 双引擎同基准对比详情，并直接输出识别率差值、Macro-F1 差值与训练速度比（`ComparisonDeltaDto`）；
   - `GET /api/v1/samples` 与 `GET /api/v1/samples/{sample_id}/image`：从本地已缓存的 `olivetti_faces.npz` 或离线样本目录只读提供内置测试人脸缩略图与 PNG 字节流（无外网请求、防路径穿越），供前端一键体验实时推理；
   - `POST /api/v1/infer`：`multipart/form-data` 上传单张人脸图像（硬限 5 MB、校验 MIME 与图像尺寸），支持指定 `run_id` 或按 `engine` 自动解析最新成功运行，复用 `InferenceService` 返回 Top-K 置信度与 `64×64` 预处理预览 PNG（Base64）。
4. **统一错误信封、CORS 与 OpenAPI 契约**：所有 `DomainError` 子类、上传越界、资源不存在与 FastAPI 请求校验错误统一映射为 `{ "error": { "code", "message", "details" } }` JSON 结构与精确 HTTP 状态码（400/404/409/413/415/422/500），不泄露内部堆栈；内置 Vite 前端开发/预览端口 CORS 白名单（支持环境变量覆盖）；在 `dnn` CLI 增加 `dnn serve` 启动子命令并登记至 `AgentContext/BuildAndTest.md`。

## 2. Non-goals
- **本单（GD-2026-0002 / Phase 1B）不创建或编写任何前端工程代码**：`frontend/**` 属第 3 棒子任务 `GD-2026-0003`（Phase 1C），本单严禁创建 `frontend/**`。
- **不提供任何写数据库或在线触发训练的 HTTP 接口**：不实现 `POST /runs` 在线训练、后台异步任务队列、WebSocket 日志流或在线数据集上传/标注接口，严格维持“CLI 训评入库 + Web 只读看板与实时单图推理”安全边界。
- **不触碰任何 Phase 1A 核心算法、预处理、模型引擎或产物存储代码**：`domain/{numpy_mlp_core,preprocessing,models,errors}.py`、`application/{sampling,inference_service}.py`、`infra/{engines/**,artifact_store,datasets,registry}.py` 全部列入 `Forbidden`。
- **不实装 Phase 2（作业 2 深层网络）模型代码，不引入 `sqlalchemy`、`pydantic-settings`、`opencv-python`、`torchvision` 或 `uvicorn[standard]` 重型扩展**。
- **不改写长期上下文正文（`Architecture.md`、`ModuleMap.md`、`Dependencies.md` 留待验收后通过 `ContextUpdateProposal.md` 回写），未经 CEO 明确授权不执行 `git commit / merge / push / tag / reset`**。

## 3. Current State
- **VERIFIED**（Git 基线与工作流状态）：仓库位于 `main` 分支，HEAD 为 `9100850d5ef2c7b034cb3a88e66cae4f3d0f0d34`（Phase 1A 验收提交），`00-ContextManifest.md` 已锁定同一 Base Commit 与 Profile Hash `sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86`；运行 `python scripts/workflow-cli.py doctor .` 退出码为 0。
- **VERIFIED**（暂存上下文原路径映射）：`FeedDrop/` 已同步 Phase 1A 验收后的最新 8 份基线文件：
  - `L1-ProjectOverview.md` -> `AgentContext/ProjectOverview.md`
  - `L1-CodingStandards.md` -> `AgentContext/CodingStandards.md`
  - `L1-BuildAndTest.md` -> `AgentContext/BuildAndTest.md`（已登记 `doctor`、`status`、`uv sync --frozen`、`ruff`、`mypy`、`pytest -v` 及 `dnn` 6 条 CLI 命令）
  - `L2-ProjectBoard.md` -> `AgentContext/ProjectBoard.md`（`GD-2026-0001` 已归档，`GD-2026-0002` 处于 `STAGING`）
  - `L2-Architecture.md` -> `AgentContext/Architecture.md`（记录四层单向架构与唯一组合根 `interfaces/container.py`）
  - `L2-ModuleMap.md` -> `AgentContext/ModuleMap.md`（记录已落地的 16 个源码模块与 `tests/`，29 passed）
  - `L2-Dependencies.md` -> `AgentContext/Dependencies.md`（注明 Phase 1B 引入 `fastapi`/`uvicorn`/`python-multipart`/`httpx` 须在 `GD-2026-0002` 中单独审批）
  - `L3-git-recent-context.txt` -> `git:recent`
- **VERIFIED**（既有接口与仓储代码事实）：
  - `src/deep_neural_network/interfaces/container.py` 已提供 `AppContainer` 与 `build_container(db_path, artifacts_dir, cache_dir)`，聚合了 `experiment_service`、`inference_service`、`repository`、`artifact_store`、`dataset_provider`、`image_codec`、`registry`。
  - `src/deep_neural_network/application/inference_service.py` 已实现 `infer_from_bytes(raw_bytes, run_id=..., top_k=...) -> InferenceOutput`，内部自动完成产物聚合 SHA-256 校验、`64×64` 灰度归一化、Base64 PNG 预览编码与 Top-K 置信度排序；注意当 `run_id` 不存在时 `InferenceService._resolve_run` 抛出的是 `ValidationError`，因此 API 层须先通过 `experiment_service.get_run` / `list_runs` 显式解析目标运行以精准区分 `404 Not Found` 与 `422 Unprocessable Content`。
  - `src/deep_neural_network/infra/sqlite_repo.py` 的 `list_runs` 目前仅支持 `task_id`、`comparison_group_id`、`engine`、`limit`，尚缺 `dataset_source` 过滤、`offset` 偏移量、`count_runs` 总数统计及 `comparison_group_id` 分组列表查询。
  - `tests/unit/test_architecture_boundaries.py`（第 73–86 行）显式断言 `infra/` 层不得导入 `fastapi` 或 `httpx`，`domain/` 与 `application/` 仅允许导入标准库与 `numpy`；本计划将全部 FastAPI/Pydantic 代码严格置于 `src/deep_neural_network/interfaces/api/`，100% 契合既有 AST 门禁。
- **VERIFIED**（`pyproject.toml` 现状）：当前 `[project].dependencies` 仅含 `numpy`、`pillow`、`scikit-learn`、`torch`，`[dependency-groups].dev` 仅含 `pytest`、`ruff`、`mypy`，`[tool.mypy]` 已开启 `strict = true`。

## 4. Constraints
- **依赖白名单硬约束（Protected Change）**：
  - `[project].dependencies` 仅允许新增：`fastapi>=0.115,<1.0`、`pydantic>=2.9,<3.0`、`uvicorn>=0.32,<1.0`、`python-multipart>=0.0.18,<1.0`。
  - `[dependency-groups].dev` 仅允许新增：`httpx>=0.28,<1.0`。
  - 全部依赖必须通过 `uv lock` 与 `uv sync` 安装在项目 `.venv` 中，禁止全局安装，禁止引入 `uvicorn[standard]`、`pydantic-settings`、`sqlalchemy`、`aiofiles` 等额外第三方包。
- **四层单向依赖硬约束**：
  - `fastapi`、`pydantic`、`uvicorn` 仅允许在 `src/deep_neural_network/interfaces/` 层导入；`domain/`、`application/`、`infra/` 严禁出现任何 Web 框架或 HTTP 库导入。
  - FastAPI 路由禁止直接实例化 `SqliteExperimentRepository` 或直接拼接 SQL，必须统一通过 `request.app.state.container`（`AppContainer`）调用服务。
- **上传安全与资源释放硬约束**：
  - `POST /api/v1/infer` 必须采用有界读取 `await file.read(max_upload_bytes + 1)`（默认 `max_upload_bytes = 5 * 1024 * 1024` 即 5 MB），超限立即返回 HTTP `413`，并在 `try...finally` 中确保 `await file.close()` 释放临时文件句柄。
  - `/api/v1/samples/{sample_id}/image` 必须使用严格正则与内存目录索引解析 `sample_id`，严禁将用户输入直接拼接进文件系统 `Path`（零路径穿越风险）。
  - SQLite 新增只读查询必须继续遵循 `with contextlib.closing(self._connect()) as conn:` 规范，防止 Windows 文件句柄锁残留。
- **严格类型与风格硬约束**：所有新增路由、DTO、异常处理器与测试代码必须在 `mypy --strict` 与 `ruff`（`E, F, I, B, UP, SIM`，行宽 100）下 0 error / 0 warning。

## 5. Proposed Design

### 5.1 关键架构选型决策表（Software Architect 评审）

#### 选型 A：实验记录 JSON 字段暴露策略与对比视图聚合位置
| 维度 | 推荐：后端强类型解析嵌套 DTO + 专用 `/comparisons` 聚合路由 | 备选 A：原样透传 SQLite `config_json` / `metrics_json` 字符串由前端 `JSON.parse` | 备选 B：修改 `domain/models.py` 将 `ExperimentRunRecord` 改为 Pydantic BaseModel |
| --- | --- | --- | --- |
| 方案 | 列表接口返回轻量 `RunSummaryDto`（提炼关键超参徽章，不含逐轮曲线大数组）；详情与对比接口在 `interfaces/api/` 解析为强类型 Pydantic 嵌套模型，并预计算 NumPy vs PyTorch 差值与加速比 | API 直接把数据库字符串列原样返回给前端 | 将 `domain/` 实体直接替换为 Pydantic 模型 |
| 收益 | 1) OpenAPI `/openapi.json` 自动产出完整嵌套 Schema，前端 TypeScript 类型一键对齐；2) 列表查询带宽开销降低 90%；3) `domain/` 维持零第三方 Web/序列化框架耦合 | 后端代码少 40 行 | 少一层 DTO 转换 |
| 成本 | `interfaces/api/schemas.py` 需维护明确的 DTO 转换函数 | 前端到处手写脆弱的 `JSON.parse`，OpenAPI 文档沦为空洞的 `string`，极易引发第 3 棒联调返工 | **直接违反** 四层架构硬规则（`domain` 禁止引入 `pydantic`）且破坏 AST 门禁测试 |
| 淘汰理由 | **推荐采用**：兼顾四层纯洁性、列表性能与前端零返工开发体验 | **淘汰**：契约弱类型，违背工业级作品集标准 | **淘汰**：破坏领域层零框架依赖不变量 |

#### 选型 B：配置管理与内置测试人脸样本供给策略
| 维度 | 推荐：标准库环境变量 `ApiSettings` + 只读 `SampleFaceCatalog`（缓存/离线目录自适应） | 备选 A：引入 `pydantic-settings` + `.env` 文件依赖 | 备选 B：不提供 `/api/v1/samples`，仅支持用户本地找图上传 |
| --- | --- | --- | --- |
| 方案 | 用零依赖 `@dataclass(frozen=True)` 读取 `DNN_*` 环境变量；同时提供只读 `/api/v1/samples` 从本地已有 `olivetti_faces.npz` 或 `offline_faces` 提取安全的测试样本缩略图与 PNG 流（无数据则返回空列表，零外网触发） | 新增 `pydantic-settings` 与 `python-dotenv` 包解析配置 | 仅暴露 `POST /api/v1/infer` |
| 收益 | 零多余外部依赖，测试可直接传参注入 `ApiSettings`；前端展示台既支持用户任意拖拽上传，又支持访客一键点击内置 Probe 人脸立即推理 | 支持复杂 `.env` 嵌套 | 少 1 个只读辅助模块 |
| 成本 | 约 80 行清晰标准库与 Pillow 编码代码 | 增加不必要外部依赖 | 访客打开作品集网页时若手头无人脸小图，无法立即体验实时推理闭环 |
| 淘汰理由 | **推荐采用**：符合最小依赖原则，大幅提升第 3 棒前端作品集交互完整度 | **淘汰**：配置项仅 6 个，标准库足矣 | **淘汰**：损失作品集开箱即用演示体验 |

### 5.2 `/api/v1/*` 路由矩阵与 HTTP 契约总览
| 方法与路径 | 用途 | 响应 DTO / Content-Type | 可能状态码 |
| --- | --- | --- | --- |
| `GET /api/v1/health` | 健康检查、SQLite 连通性与实验统计 | `HealthResponseDto` (`application/json`) | `200` |
| `GET /api/v1/tasks` | Phase 1 激活任务与 Phase 2 预留槽元数据及运行计数 | `TaskListResponseDto` (`application/json`) | `200` |
| `GET /api/v1/runs` | 多维过滤（`task_id`/`engine`/`dataset_source`/`comparison_group_id`）+ 分页（`limit`/`offset`）运行摘要 | `PaginatedRunListResponseDto` (`application/json`) | `200`, `422` |
| `GET /api/v1/runs/{run_id}` | 单次实验完整详情（超参、抽样协议、逐轮曲线、混淆矩阵、逐人指标） | `RunDetailDto` (`application/json`) | `200`, `404`, `409` |
| `GET /api/v1/comparisons` | 分页列出双引擎同基准对比实验组摘要 | `ComparisonGroupListResponseDto` (`application/json`) | `200`, `422` |
| `GET /api/v1/comparisons/latest` | 获取最新一组双引擎对比完整详情（前端首页看板默认直连） | `ComparisonDetailDto` (`application/json`) | `200`, `404` |
| `GET /api/v1/comparisons/{comparison_group_id}` | 获取指定 `comparison_group_id` 的双引擎完整详情与差值分析 | `ComparisonDetailDto` (`application/json`) | `200`, `404` |
| `GET /api/v1/samples` | 获取只读内置演示测试人脸列表（含 `64×64` Base64 缩略图与来源标签） | `SampleFaceListResponseDto` (`application/json`) | `200`, `422` |
| `GET /api/v1/samples/{sample_id}/image` | 获取指定内置演示人脸原始 `64×64` PNG 图像字节流 | `image/png` | `200`, `404` |
| `POST /api/v1/infer` | `multipart/form-data` 单图上传实时 Top-K 推理 + `64×64` 预处理预览图 | `InferenceResponseDto` (`application/json`) | `200`, `400`, `404`, `409`, `413`, `415`, `422` |

### 5.3 目标变更与新增模块结构
```text
src/deep_neural_network/
  domain/
    ports.py               # [MODIFY 增量扩展] ExperimentRepository 增加向后兼容只读分页与对比组查询签名
  application/
    experiment_service.py  # [MODIFY 增量扩展] ExperimentService 暴露 count_runs / list_comparison_groups / count_comparison_groups
  infra/
    sqlite_repo.py         # [MODIFY 增量扩展] SqliteExperimentRepository 实现 offset/dataset_source 过滤、计数与对比组查询
  interfaces/
    container.py           # [MODIFY 轻量对齐] 保持 build_container 向后兼容
    cli.py                 # [MODIFY 新增子命令] 增加 `dnn serve --host --port --reload`
    api/
      __init__.py          # [CREATE] 导出 create_app, create_default_app, ApiSettings
      settings.py          # [5.4.2 Planner 锁定核心] 环境变量与默认 CORS / 上传限制配置
      schemas.py           # [5.4.3 Planner 锁定核心] 全套强类型 Pydantic v2 DTO 与 JSON 安全解析器
      errors.py            # [5.4.4 Planner 锁定核心] API 异常类与全局统一错误信封映射器
      samples.py           # [5.4.5 Planner 锁定核心] 防路径穿越只读内置演示人脸目录服务
      routes.py            # [5.4.6 Planner 锁定核心] `/api/v1/*` 全部 10 条路由实现
      app.py               # [5.4.7 Planner 锁定核心] FastAPI 应用工厂与 CORS 装配
tests/
  integration/
    test_fastapi_api.py    # [5.5 Worker 编写补齐] 全量离线 TestClient 集成测试
```

### 5.4 FastAPI 核心框架、DTO 与路由基准代码（Planner 锁定核心实现）

> 以下 7 组核心代码已由 Planner 严格对齐既有 `domain/models.py`、`inference_service.py`、`sqlite_repo.py` 字段及 `mypy --strict` 规范编写。Worker 施工时将其落盘并补齐 CLI `serve` 子命令与集成测试。

#### 5.4.1 仓储与服务层向后兼容只读查询扩展（`ports.py`、`sqlite_repo.py`、`experiment_service.py`）
```python
# === 1) 在 src/deep_neural_network/domain/ports.py 的 ExperimentRepository 中更新/追加以下只读方法 ===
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
        dataset_source: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[ExperimentRunRecord, ...]: ...

    def count_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
    ) -> int: ...

    def list_comparison_group_ids(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[str, ...]: ...

    def count_comparison_groups(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
    ) -> int: ...


# === 2) 在 src/deep_neural_network/infra/sqlite_repo.py 的 SqliteExperimentRepository 中替换 list_runs 并追加只读方法 ===
    @staticmethod
    def _build_run_filter_clause(
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
        require_group: bool = False,
    ) -> tuple[str, list[object]]:
        clauses: list[str] = []
        params: list[object] = []
        if require_group:
            clauses.append("comparison_group_id IS NOT NULL")
        if task_id is not None:
            clauses.append("task_id = ?")
            params.append(task_id)
        if comparison_group_id is not None:
            clauses.append("comparison_group_id = ?")
            params.append(comparison_group_id)
        if engine is not None:
            clauses.append("engine = ?")
            params.append(engine)
        if dataset_source is not None:
            clauses.append("dataset_source = ?")
            params.append(dataset_source)
        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        return where_sql, params

    def list_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[ExperimentRunRecord, ...]:
        where_sql, params = self._build_run_filter_clause(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            dataset_source=dataset_source,
        )
        sql = f"""
            SELECT * FROM experiment_runs
            {where_sql}
            ORDER BY created_at DESC, run_id ASC
            LIMIT ? OFFSET ?;
        """
        params.extend([max(1, limit), max(0, offset)])
        with contextlib.closing(self._connect()) as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
            return tuple(self._row_to_record(r) for r in rows)

    def count_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
    ) -> int:
        where_sql, params = self._build_run_filter_clause(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            dataset_source=dataset_source,
        )
        sql = f"SELECT COUNT(*) AS cnt FROM experiment_runs {where_sql};"
        with contextlib.closing(self._connect()) as conn:
            row = conn.execute(sql, tuple(params)).fetchone()
            return int(row["cnt"]) if row is not None else 0

    def list_comparison_group_ids(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[str, ...]:
        where_sql, params = self._build_run_filter_clause(
            task_id=task_id,
            dataset_source=dataset_source,
            require_group=True,
        )
        sql = f"""
            SELECT comparison_group_id, MAX(created_at) AS latest_created_at
            FROM experiment_runs
            {where_sql}
            GROUP BY comparison_group_id
            ORDER BY latest_created_at DESC, comparison_group_id DESC
            LIMIT ? OFFSET ?;
        """
        params.extend([max(1, limit), max(0, offset)])
        with contextlib.closing(self._connect()) as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
            return tuple(str(r["comparison_group_id"]) for r in rows)

    def count_comparison_groups(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
    ) -> int:
        where_sql, params = self._build_run_filter_clause(
            task_id=task_id,
            dataset_source=dataset_source,
            require_group=True,
        )
        sql = f"""
            SELECT COUNT(DISTINCT comparison_group_id) AS cnt
            FROM experiment_runs
            {where_sql};
        """
        with contextlib.closing(self._connect()) as conn:
            row = conn.execute(sql, tuple(params)).fetchone()
            return int(row["cnt"]) if row is not None else 0


# === 3) 在 src/deep_neural_network/application/experiment_service.py 的 ExperimentService 中同步扩展只读转发方法 ===
    def list_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[ExperimentRunRecord, ...]:
        return self._repository.list_runs(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            dataset_source=dataset_source,
            limit=limit,
            offset=offset,
        )

    def count_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
    ) -> int:
        return self._repository.count_runs(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            dataset_source=dataset_source,
        )

    def list_comparison_group_ids(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[str, ...]:
        return self._repository.list_comparison_group_ids(
            task_id=task_id,
            dataset_source=dataset_source,
            limit=limit,
            offset=offset,
        )

    def count_comparison_groups(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
    ) -> int:
        return self._repository.count_comparison_groups(
            task_id=task_id,
            dataset_source=dataset_source,
        )
```

#### 5.4.2 `src/deep_neural_network/interfaces/api/settings.py`
```python
"""Environment-configurable settings for the FastAPI read-only & inference server."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

DEFAULT_CORS_ORIGINS: tuple[str, ...] = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
)
DEFAULT_MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


@dataclass(frozen=True, slots=True)
class ApiSettings:
    """Immutable configuration for storage paths, CORS allowlist, and upload safety limits."""

    db_path: Path = Path("data/experiments.sqlite3")
    artifacts_dir: Path = Path("data/artifacts")
    cache_dir: Path = Path("data/cache")
    samples_dir: Path = Path("data/samples/offline_faces")
    cors_origins: tuple[str, ...] = DEFAULT_CORS_ORIGINS
    max_upload_bytes: int = DEFAULT_MAX_UPLOAD_BYTES

    @classmethod
    def from_env(cls) -> ApiSettings:
        raw_origins = os.environ.get("DNN_CORS_ORIGINS", "").strip()
        origins = (
            tuple(item.strip() for item in raw_origins.split(",") if item.strip())
            if raw_origins
            else DEFAULT_CORS_ORIGINS
        )
        raw_max_bytes = os.environ.get("DNN_MAX_UPLOAD_BYTES", "").strip()
        max_bytes = int(raw_max_bytes) if raw_max_bytes else DEFAULT_MAX_UPLOAD_BYTES
        return cls(
            db_path=Path(os.environ.get("DNN_DB_PATH", "data/experiments.sqlite3")),
            artifacts_dir=Path(os.environ.get("DNN_ARTIFACTS_DIR", "data/artifacts")),
            cache_dir=Path(os.environ.get("DNN_CACHE_DIR", "data/cache")),
            samples_dir=Path(os.environ.get("DNN_SAMPLES_DIR", "data/samples/offline_faces")),
            cors_origins=origins,
            max_upload_bytes=max(1024, max_bytes),
        )
```

#### 5.4.3 `src/deep_neural_network/interfaces/api/schemas.py`
```python
"""Strongly-typed Pydantic v2 response DTOs and domain-to-HTTP mappers for `/api/v1/*`."""

from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from deep_neural_network import __version__
from deep_neural_network.domain.errors import ArtifactIntegrityError
from deep_neural_network.domain.models import (
    ExperimentRunRecord,
    InferenceOutput,
    TaskSpec,
    TaskStatus,
)


class _ApiDto(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ErrorDetailDto(_ApiDto):
    code: str = Field(..., description="Machine-readable error code.")
    message: str = Field(..., description="Human-readable diagnostic message.")
    details: list[dict[str, Any]] | None = Field(
        default=None,
        description="Optional structured field validation details.",
    )


class ErrorResponseDto(_ApiDto):
    error: ErrorDetailDto


class HealthResponseDto(_ApiDto):
    status: Literal["ok"] = "ok"
    service: str = "deep-neural-network-api"
    version: str = __version__
    active_phase: int = 1
    database_connected: bool
    total_runs: int
    total_comparison_groups: int
    timestamp_utc: str


class InputShapeDto(_ApiDto):
    channels: int
    height: int
    width: int


class TaskSpecDto(_ApiDto):
    task_id: str
    phase: int
    title: str
    status: TaskStatus
    input_shape: InputShapeDto
    supported_engines: list[str]
    description: str
    run_count: int


class TaskListResponseDto(_ApiDto):
    items: list[TaskSpecDto]


class SamplingConfigDto(_ApiDto):
    seed: int
    gallery_size: int
    probe_size: int
    train_ratio: float


class FeatureConfigDto(_ApiDto):
    feature_mode: str
    pca_components: int
    whiten: bool
    eps: float
    effective_output_dim: int


class TrainingConfigDto(_ApiDto):
    engine: str
    hidden_dim: int
    activation: str
    optimizer: str
    learning_rate: float
    weight_decay: float
    epochs: int
    batch_size: int
    seed: int
    device: str


class RunConfigDetailDto(_ApiDto):
    sampling: SamplingConfigDto
    feature: FeatureConfigDto
    training: TrainingConfigDto


class RunProtocolDto(_ApiDto):
    class_subject_ids: list[str]
    probe_class_indices: list[int]
    selected_gallery_subjects: list[str]
    selected_probe_subjects: list[str]
    train_sample_count: int
    probe_sample_count: int
    gallery_test_sample_count: int


class EpochMetricDto(_ApiDto):
    epoch: int
    train_loss: float
    train_accuracy: float
    eval_loss: float
    eval_accuracy: float


class SubjectMetricDto(_ApiDto):
    class_index: int
    subject_id: str
    is_probe: bool
    precision: float
    recall: float
    f1: float
    support: int


class RunMetricsDetailDto(_ApiDto):
    probe_accuracy: float
    probe_top3_accuracy: float
    full_gallery_accuracy: float
    macro_f1: float
    confusion_matrix: list[list[int]]
    per_subject_metrics: list[SubjectMetricDto]
    epoch_history: list[EpochMetricDto]


class RunSummaryDto(_ApiDto):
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
    gallery_size: int
    probe_size: int
    feature_mode: str
    effective_feature_dim: int
    hidden_dim: int
    activation: str
    optimizer: str
    epochs: int
    created_at: str


class PaginatedRunListResponseDto(_ApiDto):
    total: int
    limit: int
    offset: int
    items: list[RunSummaryDto]


class RunDetailDto(RunSummaryDto):
    artifact_dir: str
    artifact_sha256: str
    config: RunConfigDetailDto
    protocol: RunProtocolDto
    metrics: RunMetricsDetailDto


class ComparisonDeltaDto(_ApiDto):
    numpy_run_id: str | None
    pytorch_run_id: str | None
    probe_accuracy_diff_pytorch_minus_numpy: float | None
    macro_f1_diff_pytorch_minus_numpy: float | None
    train_speedup_numpy_over_pytorch: float | None
    higher_accuracy_engine: str | None
    faster_train_engine: str | None


class ComparisonSummaryDto(_ApiDto):
    comparison_group_id: str
    task_id: str
    dataset_source: str
    dataset_id: str
    seed: int
    created_at: str
    engines: list[str]
    numpy_probe_accuracy: float | None
    pytorch_probe_accuracy: float | None
    delta: ComparisonDeltaDto


class ComparisonGroupListResponseDto(_ApiDto):
    total: int
    limit: int
    offset: int
    items: list[ComparisonSummaryDto]


class ComparisonDetailDto(_ApiDto):
    comparison_group_id: str
    task_id: str
    dataset_source: str
    dataset_id: str
    seed: int
    created_at: str
    config_summary: RunConfigDetailDto
    protocol: RunProtocolDto
    runs: list[RunDetailDto]
    delta: ComparisonDeltaDto


class SampleFaceItemDto(_ApiDto):
    sample_id: str
    source: str
    subject_id: str
    label: str
    image_url: str
    preview_png_base64: str


class SampleFaceListResponseDto(_ApiDto):
    items: list[SampleFaceItemDto]


class PredictionItemDto(_ApiDto):
    rank: int
    class_index: int
    subject_id: str
    confidence: float


class InferenceResponseDto(_ApiDto):
    run_id: str
    task_id: str
    engine: str
    dataset_source: str
    predicted_class_index: int
    predicted_subject_id: str
    confidence: float
    latency_ms: float
    filename: str | None
    top_k: list[PredictionItemDto]
    preprocessed_preview_png_base64: str


def _parse_json_dict(raw: str, *, context: str) -> dict[str, Any]:
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ArtifactIntegrityError(f"Invalid persisted JSON in {context}: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ArtifactIntegrityError(f"Expected JSON object in {context}.")
    return parsed


def parse_run_config_dto(record: ExperimentRunRecord) -> RunConfigDetailDto:
    raw = _parse_json_dict(record.config_json, context=f"run '{record.run_id}' config_json")
    try:
        return RunConfigDetailDto.model_validate(raw)
    except Exception as exc:
        raise ArtifactIntegrityError(
            f"Persisted config_json schema mismatch for run '{record.run_id}': {exc}"
        ) from exc


def to_task_spec_dto(spec: TaskSpec, *, run_count: int) -> TaskSpecDto:
    return TaskSpecDto(
        task_id=spec.task_id,
        phase=spec.phase,
        title=spec.title,
        status=spec.status,
        input_shape=InputShapeDto(
            channels=spec.input_channels,
            height=spec.input_height,
            width=spec.input_width,
        ),
        supported_engines=list(spec.supported_engines),
        description=spec.description,
        run_count=run_count,
    )


def to_run_summary_dto(record: ExperimentRunRecord) -> RunSummaryDto:
    cfg = parse_run_config_dto(record)
    return RunSummaryDto(
        run_id=record.run_id,
        task_id=record.task_id,
        comparison_group_id=record.comparison_group_id,
        engine=record.engine,
        dataset_source=record.dataset_source,
        dataset_id=record.dataset_id,
        seed=record.seed,
        status=record.status,
        device=record.device,
        primary_metric_name=record.primary_metric_name,
        primary_accuracy=record.primary_accuracy,
        full_gallery_accuracy=record.full_gallery_accuracy,
        macro_f1=record.macro_f1,
        train_duration_ms=record.train_duration_ms,
        infer_latency_ms=record.infer_latency_ms,
        parameter_count=record.parameter_count,
        gallery_size=cfg.sampling.gallery_size,
        probe_size=cfg.sampling.probe_size,
        feature_mode=cfg.feature.feature_mode,
        effective_feature_dim=cfg.feature.effective_output_dim,
        hidden_dim=cfg.training.hidden_dim,
        activation=cfg.training.activation,
        optimizer=cfg.training.optimizer,
        epochs=cfg.training.epochs,
        created_at=record.created_at,
    )


def to_run_detail_dto(record: ExperimentRunRecord) -> RunDetailDto:
    summary = to_run_summary_dto(record)
    cfg = parse_run_config_dto(record)
    raw_proto = _parse_json_dict(record.protocol_json, context=f"run '{record.run_id}' protocol_json")
    raw_metrics = _parse_json_dict(record.metrics_json, context=f"run '{record.run_id}' metrics_json")
    try:
        proto = RunProtocolDto.model_validate(raw_proto)
        metrics = RunMetricsDetailDto.model_validate(raw_metrics)
    except Exception as exc:
        raise ArtifactIntegrityError(
            f"Persisted protocol/metrics schema mismatch for run '{record.run_id}': {exc}"
        ) from exc

    return RunDetailDto(
        **summary.model_dump(),
        artifact_dir=record.artifact_dir,
        artifact_sha256=record.artifact_sha256,
        config=cfg,
        protocol=proto,
        metrics=metrics,
    )


def build_comparison_delta(runs: list[ExperimentRunRecord]) -> ComparisonDeltaDto:
    by_engine = {r.engine: r for r in runs}
    np_run = by_engine.get("numpy_mlp")
    pt_run = by_engine.get("pytorch_mlp")
    if np_run is None or pt_run is None:
        return ComparisonDeltaDto(
            numpy_run_id=np_run.run_id if np_run else None,
            pytorch_run_id=pt_run.run_id if pt_run else None,
            probe_accuracy_diff_pytorch_minus_numpy=None,
            macro_f1_diff_pytorch_minus_numpy=None,
            train_speedup_numpy_over_pytorch=None,
            higher_accuracy_engine=None,
            faster_train_engine=None,
        )

    acc_diff = pt_run.primary_accuracy - np_run.primary_accuracy
    f1_diff = pt_run.macro_f1 - np_run.macro_f1
    speedup = (
        pt_run.train_duration_ms / np_run.train_duration_ms
        if np_run.train_duration_ms > 0.0
        else None
    )
    if abs(acc_diff) < 1e-9:
        higher_acc = "tie"
    else:
        higher_acc = "pytorch_mlp" if acc_diff > 0.0 else "numpy_mlp"
    faster = (
        "numpy_mlp"
        if np_run.train_duration_ms <= pt_run.train_duration_ms
        else "pytorch_mlp"
    )
    return ComparisonDeltaDto(
        numpy_run_id=np_run.run_id,
        pytorch_run_id=pt_run.run_id,
        probe_accuracy_diff_pytorch_minus_numpy=round(acc_diff, 6),
        macro_f1_diff_pytorch_minus_numpy=round(f1_diff, 6),
        train_speedup_numpy_over_pytorch=round(speedup, 4) if speedup is not None else None,
        higher_accuracy_engine=higher_acc,
        faster_train_engine=faster,
    )


def to_inference_response_dto(
    output: InferenceOutput,
    *,
    dataset_source: str,
    filename: str | None,
) -> InferenceResponseDto:
    return InferenceResponseDto(
        run_id=output.run_id,
        task_id=output.task_id,
        engine=output.engine,
        dataset_source=dataset_source,
        predicted_class_index=output.predicted_class_index,
        predicted_subject_id=output.predicted_subject_id,
        confidence=output.confidence,
        latency_ms=output.latency_ms,
        filename=filename,
        top_k=[
            PredictionItemDto(
                rank=item.rank,
                class_index=item.class_index,
                subject_id=item.subject_id,
                confidence=item.confidence,
            )
            for item in output.top_k
        ],
        preprocessed_preview_png_base64=output.preprocessed_preview_png_base64,
    )
```

#### 5.4.4 `src/deep_neural_network/interfaces/api/errors.py`
```python
"""HTTP error types and global exception-to-JSON-envelope handlers."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from deep_neural_network.domain.errors import (
    ArtifactIntegrityError,
    DatasetError,
    DomainError,
    ModelNotTrainedError,
    ProtocolSamplingError,
    TaskNotActiveError,
    ValidationError,
)
from deep_neural_network.interfaces.api.schemas import ErrorDetailDto, ErrorResponseDto


class ApiError(Exception):
    """Base HTTP protocol-level exception mapped to ErrorResponseDto."""

    def __init__(self, *, status_code: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


class ApiNotFoundError(ApiError):
    def __init__(self, message: str) -> None:
        super().__init__(status_code=404, code="RESOURCE_NOT_FOUND", message=message)


class UploadTooLargeError(ApiError):
    def __init__(self, max_bytes: int) -> None:
        super().__init__(
            status_code=413,
            code="PAYLOAD_TOO_LARGE",
            message=f"Uploaded file exceeds maximum allowed size of {max_bytes} bytes.",
        )


class UnsupportedMediaError(ApiError):
    def __init__(self, content_type: str) -> None:
        super().__init__(
            status_code=415,
            code="UNSUPPORTED_MEDIA_TYPE",
            message=f"Unsupported upload content_type '{content_type}'; expected image/*.",
        )


def _json_error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    details: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    payload = ErrorResponseDto(
        error=ErrorDetailDto(code=code, message=message, details=details)
    )
    return JSONResponse(status_code=status_code, content=payload.model_dump())


def _map_domain_error(exc: DomainError) -> tuple[int, str]:
    if isinstance(exc, (ArtifactIntegrityError, ModelNotTrainedError, TaskNotActiveError)):
        if isinstance(exc, TaskNotActiveError):
            return 409, "TASK_NOT_ACTIVE"
        if isinstance(exc, ModelNotTrainedError):
            return 409, "MODEL_NOT_TRAINED"
        return 409, "ARTIFACT_INTEGRITY_ERROR"
    if isinstance(exc, DatasetError):
        return 400, "INVALID_IMAGE_DATA"
    if isinstance(exc, ProtocolSamplingError):
        return 400, "PROTOCOL_SAMPLING_ERROR"
    if isinstance(exc, ValidationError):
        return 422, "DOMAIN_VALIDATION_ERROR"
    return 400, "DOMAIN_ERROR"


def register_exception_handlers(app: FastAPI) -> None:
    """Attach uniform JSON error envelope handlers without leaking internal stack traces."""

    @app.exception_handler(ApiError)
    async def handle_api_error(_request: Request, exc: ApiError) -> JSONResponse:
        return _json_error_response(
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message,
        )

    @app.exception_handler(DomainError)
    async def handle_domain_error(_request: Request, exc: DomainError) -> JSONResponse:
        status_code, code = _map_domain_error(exc)
        return _json_error_response(
            status_code=status_code,
            code=code,
            message=str(exc),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        sanitized: list[dict[str, Any]] = [
            {
                "loc": [str(part) for part in err.get("loc", ())],
                "msg": str(err.get("msg", "Invalid input")),
                "type": str(err.get("type", "value_error")),
            }
            for err in exc.errors()
        ]
        return _json_error_response(
            status_code=422,
            code="REQUEST_VALIDATION_ERROR",
            message="Request parameters or form payload failed schema validation.",
            details=sanitized,
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(_request: Request, exc: HTTPException) -> JSONResponse:
        return _json_error_response(
            status_code=exc.status_code,
            code=f"HTTP_{exc.status_code}",
            message=str(exc.detail),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, _exc: Exception) -> JSONResponse:
        return _json_error_response(
            status_code=500,
            code="INTERNAL_SERVER_ERROR",
            message="An unexpected internal server error occurred.",
        )
```

#### 5.4.5 `src/deep_neural_network/interfaces/api/samples.py`
```python
"""Read-only demo face sample catalog with strict allowlist ID resolution (zero path traversal)."""

from __future__ import annotations

import base64
from pathlib import Path
import re

import numpy as np

from deep_neural_network.domain.ports import ImageCodec
from deep_neural_network.infra.datasets import ALLOWED_IMAGE_EXTENSIONS
from deep_neural_network.interfaces.api.errors import ApiNotFoundError
from deep_neural_network.interfaces.api.schemas import SampleFaceItemDto

_OLIVETTI_ID_RE = re.compile(r"^olivetti-(\d{1,3})$")
_OFFLINE_ID_RE = re.compile(r"^offline-([A-Za-z0-9_-]{1,32})-([A-Za-z0-9_.-]{1,64})$")


class SampleFaceCatalog:
    """Serves read-only test face thumbnails from local Olivetti cache or offline directory."""

    def __init__(
        self,
        *,
        cache_dir: Path,
        samples_dir: Path,
        image_codec: ImageCodec,
    ) -> None:
        self._cache_dir = cache_dir
        self._samples_dir = samples_dir
        self._image_codec = image_codec

    def list_samples(self, *, limit: int = 12) -> list[SampleFaceItemDto]:
        items: list[SampleFaceItemDto] = []
        olivetti_npz = self._cache_dir / "olivetti_faces.npz"
        if olivetti_npz.is_file():
            items.extend(self._list_olivetti_samples(olivetti_npz, limit=limit))
        if len(items) < limit and self._samples_dir.is_dir():
            items.extend(
                self._list_directory_samples(self._samples_dir, limit=limit - len(items))
            )
        return items[:limit]

    def get_sample_png_bytes(self, sample_id: str) -> bytes:
        olivetti_match = _OLIVETTI_ID_RE.fullmatch(sample_id)
        if olivetti_match is not None:
            flat_idx = int(olivetti_match.group(1))
            olivetti_npz = self._cache_dir / "olivetti_faces.npz"
            if not olivetti_npz.is_file():
                raise ApiNotFoundError(f"Sample '{sample_id}' is unavailable (cache not found).")
            with np.load(olivetti_npz, allow_pickle=False) as data:
                images = np.asarray(data["images"], dtype=np.float32)
                if flat_idx < 0 or flat_idx >= images.shape[0]:
                    raise ApiNotFoundError(f"Sample index out of range: '{sample_id}'.")
                face = np.clip(images[flat_idx], 0.0, 1.0).astype(np.float32, copy=False)
            b64 = self._image_codec.encode_preview_png_base64(face)
            return base64.b64decode(b64)

        offline_match = _OFFLINE_ID_RE.fullmatch(sample_id)
        if offline_match is not None:
            subj_name, file_name = offline_match.group(1), offline_match.group(2)
            if ".." in file_name or Path(file_name).suffix.lower() not in ALLOWED_IMAGE_EXTENSIONS:
                raise ApiNotFoundError(f"Invalid sample identifier: '{sample_id}'.")
            base_resolved = self._samples_dir.resolve()
            candidate = (self._samples_dir / subj_name / file_name).resolve()
            if base_resolved not in candidate.parents or not candidate.is_file():
                raise ApiNotFoundError(f"Sample '{sample_id}' was not found.")
            face = self._image_codec.decode_face_64x64(candidate.read_bytes())
            b64 = self._image_codec.encode_preview_png_base64(face)
            return base64.b64decode(b64)

        raise ApiNotFoundError(f"Sample '{sample_id}' does not match any valid sample ID format.")

    def _list_olivetti_samples(self, npz_file: Path, *, limit: int) -> list[SampleFaceItemDto]:
        results: list[SampleFaceItemDto] = []
        with np.load(npz_file, allow_pickle=False) as data:
            images = np.asarray(data["images"], dtype=np.float32)
            raw_labels = data["labels"] if "labels" in data else data["target"]
            labels = np.asarray(raw_labels, dtype=np.int64)
            unique_lbls = np.unique(labels)
            for lbl in unique_lbls[:limit]:
                indices = np.flatnonzero(labels == lbl)
                if indices.size == 0:
                    continue
                chosen_idx = int(indices[-1])  # last pose per subject (typically held-out)
                face = np.clip(images[chosen_idx], 0.0, 1.0).astype(np.float32, copy=False)
                b64 = self._image_codec.encode_preview_png_base64(face)
                subj = f"olivetti_{int(lbl):02d}"
                sid = f"olivetti-{chosen_idx}"
                results.append(
                    SampleFaceItemDto(
                        sample_id=sid,
                        source="olivetti",
                        subject_id=subj,
                        label=f"{subj} (sample #{chosen_idx})",
                        image_url=f"/api/v1/samples/{sid}/image",
                        preview_png_base64=b64,
                    )
                )
        return results

    def _list_directory_samples(self, root_dir: Path, *, limit: int) -> list[SampleFaceItemDto]:
        results: list[SampleFaceItemDto] = []
        subj_dirs = sorted([p for p in root_dir.iterdir() if p.is_dir()], key=lambda p: p.name)
        for subj_dir in subj_dirs:
            if len(results) >= limit:
                break
            files = sorted(
                [
                    p
                    for p in subj_dir.iterdir()
                    if p.is_file() and p.suffix.lower() in ALLOWED_IMAGE_EXTENSIONS
                ],
                key=lambda p: p.name,
            )
            if not files:
                continue
            chosen = files[-1]
            face = self._image_codec.decode_face_64x64(chosen.read_bytes())
            b64 = self._image_codec.encode_preview_png_base64(face)
            sid = f"offline-{subj_dir.name}-{chosen.name}"
            results.append(
                SampleFaceItemDto(
                    sample_id=sid,
                    source="directory",
                    subject_id=subj_dir.name,
                    label=f"{subj_dir.name} ({chosen.name})",
                    image_url=f"/api/v1/samples/{sid}/image",
                    preview_png_base64=b64,
                )
            )
        return results
```

#### 5.4.6 `src/deep_neural_network/interfaces/api/routes.py`
```python
"""FastAPI `/api/v1` router for health, tasks, runs, comparisons, samples, and live inference."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated, Literal, cast

from fastapi import APIRouter, Depends, File, Form, Query, Request, Response, UploadFile

from deep_neural_network.domain.errors import DatasetError, ValidationError
from deep_neural_network.domain.models import ExperimentRunRecord
from deep_neural_network.interfaces.api.errors import (
    ApiNotFoundError,
    UnsupportedMediaError,
    UploadTooLargeError,
)
from deep_neural_network.interfaces.api.samples import SampleFaceCatalog
from deep_neural_network.interfaces.api.schemas import (
    ComparisonDetailDto,
    ComparisonGroupListResponseDto,
    ComparisonSummaryDto,
    HealthResponseDto,
    InferenceResponseDto,
    PaginatedRunListResponseDto,
    RunDetailDto,
    SampleFaceListResponseDto,
    TaskListResponseDto,
    build_comparison_delta,
    to_inference_response_dto,
    to_run_detail_dto,
    to_run_summary_dto,
    to_task_spec_dto,
)
from deep_neural_network.interfaces.api.settings import ApiSettings
from deep_neural_network.interfaces.container import AppContainer

api_v1_router = APIRouter(prefix="/api/v1", tags=["v1"])


def get_container(request: Request) -> AppContainer:
    return cast(AppContainer, request.app.state.container)


def get_settings(request: Request) -> ApiSettings:
    return cast(ApiSettings, request.app.state.settings)


def get_sample_catalog(request: Request) -> SampleFaceCatalog:
    return cast(SampleFaceCatalog, request.app.state.sample_catalog)


def _sort_comparison_runs(runs: tuple[ExperimentRunRecord, ...]) -> list[ExperimentRunRecord]:
    order = {"numpy_mlp": 0, "pytorch_mlp": 1}
    return sorted(runs, key=lambda r: (order.get(r.engine, 99), r.created_at, r.run_id))


def _build_comparison_detail(
    group_id: str,
    runs: tuple[ExperimentRunRecord, ...],
) -> ComparisonDetailDto:
    if not runs:
        raise ApiNotFoundError(f"Comparison group '{group_id}' was not found.")
    ordered = _sort_comparison_runs(runs)
    details = [to_run_detail_dto(r) for r in ordered]
    anchor = details[0]
    return ComparisonDetailDto(
        comparison_group_id=group_id,
        task_id=anchor.task_id,
        dataset_source=anchor.dataset_source,
        dataset_id=anchor.dataset_id,
        seed=anchor.seed,
        created_at=max(r.created_at for r in ordered),
        config_summary=anchor.config,
        protocol=anchor.protocol,
        runs=details,
        delta=build_comparison_delta(ordered),
    )


@api_v1_router.get("/health", response_model=HealthResponseDto)
def get_health(
    container: Annotated[AppContainer, Depends(get_container)],
) -> HealthResponseDto:
    total_runs = container.experiment_service.count_runs()
    total_groups = container.experiment_service.count_comparison_groups()
    return HealthResponseDto(
        database_connected=True,
        total_runs=total_runs,
        total_comparison_groups=total_groups,
        timestamp_utc=datetime.now(UTC).isoformat(),
    )


@api_v1_router.get("/tasks", response_model=TaskListResponseDto)
def list_tasks(
    container: Annotated[AppContainer, Depends(get_container)],
) -> TaskListResponseDto:
    specs = container.experiment_service.list_tasks()
    items = [
        to_task_spec_dto(
            spec,
            run_count=container.experiment_service.count_runs(task_id=spec.task_id),
        )
        for spec in specs
    ]
    return TaskListResponseDto(items=items)


@api_v1_router.get("/runs", response_model=PaginatedRunListResponseDto)
def list_runs(
    container: Annotated[AppContainer, Depends(get_container)],
    task_id: Annotated[str | None, Query()] = None,
    engine: Annotated[str | None, Query()] = None,
    dataset_source: Annotated[str | None, Query()] = None,
    comparison_group_id: Annotated[str | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PaginatedRunListResponseDto:
    total = container.experiment_service.count_runs(
        task_id=task_id,
        comparison_group_id=comparison_group_id,
        engine=engine,
        dataset_source=dataset_source,
    )
    records = container.experiment_service.list_runs(
        task_id=task_id,
        comparison_group_id=comparison_group_id,
        engine=engine,
        dataset_source=dataset_source,
        limit=limit,
        offset=offset,
    )
    return PaginatedRunListResponseDto(
        total=total,
        limit=limit,
        offset=offset,
        items=[to_run_summary_dto(r) for r in records],
    )


@api_v1_router.get("/runs/{run_id}", response_model=RunDetailDto)
def get_run_detail(
    run_id: str,
    container: Annotated[AppContainer, Depends(get_container)],
) -> RunDetailDto:
    record = container.experiment_service.get_run(run_id)
    if record is None:
        raise ApiNotFoundError(f"Experiment run '{run_id}' was not found.")
    return to_run_detail_dto(record)


@api_v1_router.get("/comparisons", response_model=ComparisonGroupListResponseDto)
def list_comparisons(
    container: Annotated[AppContainer, Depends(get_container)],
    task_id: Annotated[str | None, Query()] = None,
    dataset_source: Annotated[str | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> ComparisonGroupListResponseDto:
    total = container.experiment_service.count_comparison_groups(
        task_id=task_id,
        dataset_source=dataset_source,
    )
    group_ids = container.experiment_service.list_comparison_group_ids(
        task_id=task_id,
        dataset_source=dataset_source,
        limit=limit,
        offset=offset,
    )
    items: list[ComparisonSummaryDto] = []
    for gid in group_ids:
        group_runs = _sort_comparison_runs(
            container.experiment_service.list_runs(comparison_group_id=gid, limit=10)
        )
        if not group_runs:
            continue
        by_eng = {r.engine: r for r in group_runs}
        anchor = group_runs[0]
        items.append(
            ComparisonSummaryDto(
                comparison_group_id=gid,
                task_id=anchor.task_id,
                dataset_source=anchor.dataset_source,
                dataset_id=anchor.dataset_id,
                seed=anchor.seed,
                created_at=max(r.created_at for r in group_runs),
                engines=[r.engine for r in group_runs],
                numpy_probe_accuracy=(
                    by_eng["numpy_mlp"].primary_accuracy if "numpy_mlp" in by_eng else None
                ),
                pytorch_probe_accuracy=(
                    by_eng["pytorch_mlp"].primary_accuracy if "pytorch_mlp" in by_eng else None
                ),
                delta=build_comparison_delta(group_runs),
            )
        )
    return ComparisonGroupListResponseDto(
        total=total,
        limit=limit,
        offset=offset,
        items=items,
    )


@api_v1_router.get("/comparisons/latest", response_model=ComparisonDetailDto)
def get_latest_comparison(
    container: Annotated[AppContainer, Depends(get_container)],
    task_id: Annotated[str | None, Query()] = None,
    dataset_source: Annotated[str | None, Query()] = None,
) -> ComparisonDetailDto:
    group_ids = container.experiment_service.list_comparison_group_ids(
        task_id=task_id,
        dataset_source=dataset_source,
        limit=1,
        offset=0,
    )
    if not group_ids:
        raise ApiNotFoundError("No paired comparison experiment groups found in repository.")
    gid = group_ids[0]
    runs = container.experiment_service.list_runs(comparison_group_id=gid, limit=10)
    return _build_comparison_detail(gid, runs)


@api_v1_router.get("/comparisons/{comparison_group_id}", response_model=ComparisonDetailDto)
def get_comparison_detail(
    comparison_group_id: str,
    container: Annotated[AppContainer, Depends(get_container)],
) -> ComparisonDetailDto:
    runs = container.experiment_service.list_runs(
        comparison_group_id=comparison_group_id,
        limit=10,
    )
    return _build_comparison_detail(comparison_group_id, runs)


@api_v1_router.get("/samples", response_model=SampleFaceListResponseDto)
def list_demo_samples(
    catalog: Annotated[SampleFaceCatalog, Depends(get_sample_catalog)],
    limit: Annotated[int, Query(ge=1, le=40)] = 12,
) -> SampleFaceListResponseDto:
    return SampleFaceListResponseDto(items=catalog.list_samples(limit=limit))


@api_v1_router.get("/samples/{sample_id}/image")
def get_demo_sample_image(
    sample_id: str,
    catalog: Annotated[SampleFaceCatalog, Depends(get_sample_catalog)],
) -> Response:
    png_bytes = catalog.get_sample_png_bytes(sample_id)
    return Response(content=png_bytes, media_type="image/png")


@api_v1_router.post("/infer", response_model=InferenceResponseDto)
async def infer_face_image(
    container: Annotated[AppContainer, Depends(get_container)],
    settings: Annotated[ApiSettings, Depends(get_settings)],
    file: Annotated[UploadFile, File(description="Face image file (PNG/JPEG/PGM/BMP)")],
    run_id: Annotated[str | None, Form()] = None,
    engine: Annotated[Literal["numpy_mlp", "pytorch_mlp"] | None, Form()] = None,
    top_k: Annotated[int, Form(ge=1, le=15)] = 5,
) -> InferenceResponseDto:
    try:
        content_type = (file.content_type or "").strip().lower()
        if (
            content_type
            and not content_type.startswith("image/")
            and content_type != "application/octet-stream"
        ):
            raise UnsupportedMediaError(content_type)

        raw_bytes = await file.read(settings.max_upload_bytes + 1)
    finally:
        await file.close()

    if len(raw_bytes) == 0:
        raise DatasetError("Uploaded image file is empty.")
    if len(raw_bytes) > settings.max_upload_bytes:
        raise UploadTooLargeError(settings.max_upload_bytes)

    cleaned_run_id = run_id.strip() if run_id and run_id.strip() else None
    target_record: ExperimentRunRecord | None = None
    if cleaned_run_id is not None:
        target_record = container.experiment_service.get_run(cleaned_run_id)
        if target_record is None:
            raise ApiNotFoundError(f"Experiment run '{cleaned_run_id}' was not found.")
        if target_record.status != "COMPLETED":
            raise ValidationError(
                f"Experiment run '{cleaned_run_id}' is not COMPLETED (status={target_record.status})."
            )
    else:
        candidates = container.experiment_service.list_runs(engine=engine, limit=25)
        for item in candidates:
            if item.status == "COMPLETED":
                target_record = item
                break
        if target_record is None:
            qualifier = f" for engine='{engine}'" if engine else ""
            raise ApiNotFoundError(
                f"No completed experiment run found in repository{qualifier}."
            )

    output = container.inference_service.infer_from_bytes(
        raw_bytes,
        run_id=target_record.run_id,
        top_k=top_k,
    )
    return to_inference_response_dto(
        output,
        dataset_source=target_record.dataset_source,
        filename=file.filename,
    )
```

#### 5.4.7 `src/deep_neural_network/interfaces/api/app.py` 与 `__init__.py`
```python
# === File 1: src/deep_neural_network/interfaces/api/app.py ===
"""FastAPI application factory assembling CORS, AppContainer, and `/api/v1` routes."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from deep_neural_network import __version__
from deep_neural_network.interfaces.api.errors import register_exception_handlers
from deep_neural_network.interfaces.api.routes import api_v1_router
from deep_neural_network.interfaces.api.samples import SampleFaceCatalog
from deep_neural_network.interfaces.api.settings import ApiSettings
from deep_neural_network.interfaces.container import AppContainer, build_container


def create_app(
    *,
    settings: ApiSettings | None = None,
    container: AppContainer | None = None,
) -> FastAPI:
    """Build a configured FastAPI application instance backed by AppContainer."""
    resolved_settings = settings or ApiSettings.from_env()
    resolved_container = container or build_container(
        db_path=resolved_settings.db_path,
        artifacts_dir=resolved_settings.artifacts_dir,
        cache_dir=resolved_settings.cache_dir,
    )
    sample_catalog = SampleFaceCatalog(
        cache_dir=resolved_settings.cache_dir,
        samples_dir=resolved_settings.samples_dir,
        image_codec=resolved_container.image_codec,
    )

    app = FastAPI(
        title="Deep Neural Network Experiment & Face Recognition API",
        description=(
            "Phase 1 read-only experiment leaderboard, NumPy vs PyTorch comparison analytics, "
            "and real-time single-face Top-K inference backend (with Phase 2 extension slot)."
        ),
        version=__version__,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )
    app.state.settings = resolved_settings
    app.state.container = resolved_container
    app.state.sample_catalog = sample_catalog

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(resolved_settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    app.include_router(api_v1_router)
    return app


def create_default_app() -> FastAPI:
    """Zero-arg ASGI factory entrypoint for `uvicorn --factory`."""
    return create_app()


# === File 2: src/deep_neural_network/interfaces/api/__init__.py ===
"""FastAPI HTTP interface package."""

from deep_neural_network.interfaces.api.app import create_app, create_default_app
from deep_neural_network.interfaces.api.settings import ApiSettings

__all__ = ["ApiSettings", "create_app", "create_default_app"]
```

### 5.5 Worker 外围修缮、CLI 接线与测试清单
Worker 落盘第 5.4 节核心代码后，需完成以下 4 项工程装配与测试闭环：
1. **`pyproject.toml` 与 `.venv` 依赖同步**：
   - 在 `[project].dependencies` 追加 `"fastapi>=0.115,<1.0"`、`"pydantic>=2.9,<3.0"`、`"uvicorn>=0.32,<1.0"`、`"python-multipart>=0.0.18,<1.0"`；在 `[dependency-groups].dev` 追加 `"httpx>=0.28,<1.0"`；执行 `uv lock` 与 `uv sync`。
2. **`interfaces/cli.py` 新增 `serve` 子命令**：
   - 增加 `dnn serve` 子命令，支持 `--host`（默认 `127.0.0.1`）、`--port`（默认 `8000`）、`--samples-dir`（默认 `data/samples/offline_faces`）及既有 `--db-path` / `--artifacts-dir` / `--cache-dir`；内部构造 `ApiSettings` 与 `create_app(settings=..., container=container)` 并调用 `uvicorn.run(app, host=..., port=...)`（注意：仅在 `cmd == "serve"` 分支内执行 `uvicorn.run`，确保普通 CLI 命令零额外启动开销）。
3. **`tests/integration/test_fastapi_api.py` 全量离线集成测试**：
   - 使用 `tmp_path` 隔离的 `AppContainer` + `synthetic_dataset_dir` 夹具（例如快速跑 `epochs=15` 的 `run_paired_comparison` 种入真实双引擎对比记录与产物），通过 `fastapi.testclient.TestClient` 覆盖：
     - `GET /api/v1/health`（`total_runs`、`total_comparison_groups` 精确对账）与 `GET /api/openapi.json`（OpenAPI 3.1 文档生成成功且包含全部 `/api/v1/*` 路径）；
     - `GET /api/v1/tasks`（返回 `assgts_1_shallow_face` `ACTIVE` `run_count=2` 与 `assgts_2_deep_vision` `PLANNED` `run_count=0`）；
     - `GET /api/v1/runs`（验证 `engine`、`dataset_source` 过滤及 `limit=1&offset=1` 分页 `total=2`）与 `GET /api/v1/runs/{run_id}`（验证强类型 `config`、`protocol`、`metrics.epoch_history`、`metrics.confusion_matrix`；未知 ID 返回 `404` `RESOURCE_NOT_FOUND`）；
     - `GET /api/v1/comparisons`、`GET /api/v1/comparisons/latest`、`GET /api/v1/comparisons/{group_id}`（验证双引擎顺序、`delta` 差值与速度比；空库及未知组 ID 返回 `404`）；
     - `GET /api/v1/samples`、`GET /api/v1/samples/{sample_id}/image`（验证返回合法 `image/png`，且恶意穿越 ID 如 `offline-..-secret.png` 返回 `404`）；
     - `POST /api/v1/infer`（验证合法 PNG 上传返回 `200`、Top-K 概率和非空 Base64 预览；按 `engine="pytorch_mlp"` 自动选运行；空文件/损坏字节返回 `400` `INVALID_IMAGE_DATA`；未知 `run_id` 返回 `404`；超 `max_upload_bytes` 返回 `413` `PAYLOAD_TOO_LARGE`；`text/plain` MIME 返回 `415` `UNSUPPORTED_MEDIA_TYPE`；`top_k=0` 返回 `422` `REQUEST_VALIDATION_ERROR`；篡改模型权重字节后返回 `409` `ARTIFACT_INTEGRITY_ERROR`）；
     - CORS 预检（`OPTIONS /api/v1/infer` 携带 `Origin: http://localhost:5173` 返回 `access-control-allow-origin: http://localhost:5173`）。
4. **本地真实 HTTP 进程烟雾验证与 `AgentContext/BuildAndTest.md` 门禁更新**：
   - 用短生命周期子进程实启 `uvicorn` / `dnn serve`，发起真实本地 HTTP 请求验证 `/api/v1/health`、`/api/openapi.json` 与 `/api/v1/infer` 退出后干净回收子进程，并将新增 API 测试与服务启动命令补入 `AgentContext/BuildAndTest.md`。

## 6. File Scope
### Write Boundaries
- MODIFY `pyproject.toml`
- MODIFY `uv.lock`
- MODIFY `src/deep_neural_network/domain/ports.py`
- MODIFY `src/deep_neural_network/infra/sqlite_repo.py`
- MODIFY `src/deep_neural_network/application/experiment_service.py`
- MODIFY `src/deep_neural_network/interfaces/container.py`
- MODIFY `src/deep_neural_network/interfaces/cli.py`
- MODIFY `AgentContext/BuildAndTest.md`
- CREATE `src/deep_neural_network/interfaces/api/**`
- CREATE `tests/integration/test_fastapi_api.py`

### Forbidden
- `.agents/**`
- `scripts/workflow-cli.py`
- `scripts/workflow_kit/**`
- `AGENTS.md`
- `.gitignore`
- `.gitattributes`
- `README.md`
- `LICENSE`
- `docs/assignments/**`
- `AgentContext/WorkflowLock.toml`
- `AgentContext/WorkflowProfile.toml`
- `AgentContext/RoleModelPolicy.md`
- `AgentContext/Architecture.md`
- `AgentContext/ModuleMap.md`
- `AgentContext/Dependencies.md`
- `AgentContext/ProjectOverview.md`
- `AgentContext/CodingStandards.md`
- `AgentContext/DecisionLog.md`
- `AgentContext/KnownIssues.md`
- `AgentContext/AgentReadme.md`
- `AgentContext/Tasks/Templates/**`
- `src/deep_neural_network/domain/errors.py`
- `src/deep_neural_network/domain/models.py`
- `src/deep_neural_network/domain/preprocessing.py`
- `src/deep_neural_network/domain/numpy_mlp_core.py`
- `src/deep_neural_network/application/sampling.py`
- `src/deep_neural_network/application/inference_service.py`
- `src/deep_neural_network/infra/engines/**`
- `src/deep_neural_network/infra/artifact_store.py`
- `src/deep_neural_network/infra/datasets.py`
- `src/deep_neural_network/infra/registry.py`
- `frontend/**`

### Read Policy
- REPO_READ_ONLY_EXCEPT_SENSITIVE

### Protected Changes
- 本计划显式申请并锁定新增 4 个运行时依赖（`fastapi>=0.115,<1.0`、`pydantic>=2.9,<3.0`、`uvicorn>=0.32,<1.0`、`python-multipart>=0.0.18,<1.0`）与 1 个开发依赖（`httpx>=0.28,<1.0`）；超出上述 5 个包之外的任何依赖变动必须立即停止并升版重审
- 修改 `Forbidden` 列表中的任何 Phase 1A 核心算法、预处理、双引擎、产物存储或长期上下文文件必须立即停止并报告
- 在 `/api/v1/*` 暴露任何修改数据库、删除产物或在线触发重型训练的写接口，或提前创建 `frontend/**` 目录必须停止并升版重审

## 7. Execution Steps
| # | 前置条件 | 路径/位置 | 操作 | 预期结果 | 检查方式 |
| --- | --- | --- | --- | --- | --- |
| 1 | `Plan-v01.md` 已获 CEO 改为 `APPROVED` 且 `ApprovalRecord.md` 通过 `--for worker` 校验；已切至分支 `ai/GD-2026-0002`（或按 CEO 批准条件） | `pyproject.toml`、`uv.lock` | 在 `pyproject.toml` 按第 4 章锁定范围添加 `fastapi`、`pydantic`、`uvicorn`、`python-multipart` 与 dev `httpx`；运行 `uv lock` 与 `uv sync` | `.venv` 完成 Web 依赖隔离安装，`uv.lock` 更新 | `uv run python -c "import fastapi, pydantic, uvicorn, multipart, httpx; print('OK')"` 退出码 0 |
| 2 | Step 1 依赖就绪 | `src/deep_neural_network/domain/ports.py`、`infra/sqlite_repo.py`、`application/experiment_service.py` | 按第 5.4.1 节增量添加向后兼容的只读分页计数与 `comparison_group_id` 分组查询方法 | 既有 29 个测试全部回归通过且 `mypy` 0 error | `uv run mypy src` 与 `uv run pytest -v` 均退出码 0 |
| 3 | Step 2 仓储只读扩展通过 | `src/deep_neural_network/interfaces/api/`、`interfaces/cli.py` | 按第 5.4.2–5.4.7 节落盘 `__init__.py`、`settings.py`、`schemas.py`、`errors.py`、`samples.py`、`routes.py`、`app.py`；在 `cli.py` 增加 `dnn serve` 子命令（必要时在 `container.py` 保持路径透传一致） | FastAPI 应用工厂可导入，AST 分层边界测试与 `mypy --strict` 全绿 | `uv run mypy src` 与 `uv run pytest tests/unit/test_architecture_boundaries.py -v` 均退出码 0 |
| 4 | Step 3 API 模块就绪 | `tests/integration/test_fastapi_api.py` | 按第 5.5 节清单编写离线 `TestClient` 集成测试，覆盖全部 10 条 `/api/v1/*` 路由正常流、分页过滤、双引擎差值、上传推理、CORS 预检、OpenAPI 文档与 400/404/409/413/415/422 错误信封 | 全量离线单元与集成测试 100% 通过，`ruff` 与 `mypy` 零告警 | `uv run ruff check src tests`、`uv run ruff format --check src tests`、`uv run mypy src tests`、`uv run pytest -v` 全部退出码 0 |
| 5 | Step 4 离线测试全绿 | 本地回环端口与 `AgentContext/BuildAndTest.md` | 使用短生命周期受控子进程启动 `uv run dnn serve --host 127.0.0.1 --port 18080`，通过 Python `httpx` 实测 `/api/v1/health`、`/api/openapi.json`、`/api/v1/tasks` 与 `/api/v1/infer` 真实 TCP 请求后确定性终止子进程；将验证通过的 API 测试与启动命令登记至 `AgentContext/BuildAndTest.md` | 真实 ASGI 服务启动与请求响应无误，无残留僵尸进程，门禁文档同步 | 运行第 10 章全部验证命令并输出 `ExecutionReport-A01.md` |

## 8. Engineering Rules
- **Preflight 清单显式路径规则**：Worker 在 `ExecutionReport-A01.md` 的 `Planned Writes` 中必须**逐行写出每个文件的完整相对路径**（例如逐行写 `src/deep_neural_network/interfaces/api/app.py`、`routes.py` 等，**严禁使用 `{a,b}` 花括号简写**），确保 `validate --for watchdog` 零未计划改动告警。
- **架构单向性红线**：严禁在 `domain/`、`application/`、`infra/` 的任何文件中导入 `fastapi`、`starlette`、`pydantic`、`uvicorn` 或 `httpx`；所有 HTTP 协议转换与状态码判断一律收敛在 `src/deep_neural_network/interfaces/api/`。
- **句柄、流与子进程确定性回收**：`UploadFile` 读取必须在 `try...finally` 中调用 `await file.close()`；SQLite 查询必须使用 `contextlib.closing`；实启 `uvicorn` 做真实 TCP 烟雾验证时必须在 `try...finally` 中 `proc.terminate()` + `proc.wait(timeout=5)`，严禁遗留后台常驻端口占用进程。
- **不泄露堆栈与防路径穿越**：全局 `Exception` 兜底处理器严禁把 Python `traceback` 或本地绝对路径写入 HTTP 响应体；`/api/v1/samples/{sample_id}/image` 必须严格校验正则并核验 `.resolve()` 位于允许根目录内。
- **路由注册顺序铁律**：在 `routes.py` 中，静态路径 `GET /comparisons/latest` 必须声明在动态参数路径 `GET /comparisons/{comparison_group_id}` 之前，防止 `"latest"` 被误捕获为 `comparison_group_id`。

## 9. Acceptance Criteria
| AC | Class | Executor | Criterion | Primary Evidence |
| --- | --- | --- | --- | --- |
| AC-01 | WORKER_AUTOMATABLE | WORKER | 工作流完整性与受控 Web 依赖装配：`python scripts/workflow-cli.py doctor .` 与 `status .` 退出码均为 0；`pyproject.toml` 仅新增批准的 5 个包（`fastapi`、`pydantic`、`uvicorn`、`python-multipart`、dev `httpx`），`uv sync --frozen` 退出码 0；`AgentContext/BuildAndTest.md` 已补齐经实测的 FastAPI 测试与启动命令。 | COMMAND+EXIT_CODE+DIFF |
| AC-02 | WORKER_AUTOMATABLE | WORKER | 四层单向架构不变量与 Phase 1A 零回归：`tests/unit/test_architecture_boundaries.py` 全部 PASS（证实 `domain`/`application`/`infra` 零 Web 框架反向导入）；既有 29 个 Phase 1A 单元与 CLI 集成测试 100% 回归通过；`Forbidden` 中的核心算法与模型文件零改动。 | COMMAND+EXIT_CODE+TEST_RESULT+DIFF |
| AC-03 | WORKER_AUTOMATABLE | WORKER | 静态质量与严格类型检查全绿：`uv run ruff check src tests`、`uv run ruff format --check src tests`、`uv run mypy src tests`（`strict = true`）全部 0 error / 0 warning，退出码均为 0。 | COMMAND+EXIT_CODE+LOG |
| AC-04 | WORKER_AUTOMATABLE | WORKER | 只读看板、任务扩展槽与双引擎对比 API 契约验证：离线集成测试证实 `GET /api/v1/health`、`GET /api/v1/tasks`（含 `assgts_1_shallow_face` `ACTIVE` 与 `assgts_2_deep_vision` `PLANNED`）、`GET /api/v1/runs`（过滤与 `limit`/`offset` 分页总数一致）、`GET /api/v1/runs/{run_id}`（强类型解析 `config`/`protocol`/`metrics`）、`GET /api/v1/comparisons`、`/comparisons/latest`、`/comparisons/{group_id}`（含 `delta` 准确率差值与速度比）及 `/samples` 全部返回 200 与合规 Schema。 | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-05 | WORKER_AUTOMATABLE | WORKER | 单图实时推理、错误信封映射与 CORS / OpenAPI 门禁：离线集成测试证实 `POST /api/v1/infer` 正常返回 Top-K 置信度与非空 `preprocessed_preview_png_base64`；未知运行/对比组/样本及路径穿越尝试返回 `404`，空文件/坏图像返回 `400`，篡改产物哈希返回 `409`，超限上传返回 `413`，非法 MIME 返回 `415`，参数越界返回 `422`，且错误体统一符合 `ErrorResponseDto`；`Origin: http://localhost:5173` 预检返回合法 CORS 头，`/api/openapi.json` 包含全部 10 条 `/api/v1/*` 路径。 | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-06 | WORKER_AUTOMATABLE | WORKER | 真实本地 ASGI 服务进程端到端烟雾验证：通过短生命周期子进程实启 `uv run dnn serve` 并在本机回环地址完成真实 TCP HTTP 请求（覆盖 `/api/v1/health`、`/api/openapi.json`、`/api/v1/comparisons/latest` 与 `POST /api/v1/infer`），全部返回 HTTP 200 且进程干净退出无残留。 | COMMAND+EXIT_CODE+RUNTIME_OUTPUT |
| AC-07 | CEO_MANUAL_ACCEPTANCE | CEO | CEO 审阅 `/api/openapi.json` 路由与 DTO 清晰度、错误状态码契约及真实服务响应摘要，确认可直接支撑第 3 棒 `GD-2026-0003`（React/Vite 作品集展示台）零返工接入。 | RUNTIME_OUTPUT+OBSERVATION |

## 10. Test Plan
| AC | Command / Action | CWD | Expected |
| --- | --- | --- | --- |
| AC-01 | `python scripts/workflow-cli.py doctor . ; python scripts/workflow-cli.py status . ; uv sync --frozen` | `.` | 3 条命令全部 exit 0，`status` 报告 `modified=0 missing=0 invalid=0` |
| AC-02 | `uv run pytest tests/unit/ tests/integration/test_cli_sqlite_pipeline.py -v` | `.` | exit 0，AST 架构边界测试与既有 29 个 Phase 1A 用例 100% PASS |
| AC-03 | `uv run ruff check src tests ; uv run ruff format --check src tests ; uv run mypy src tests` | `.` | 3 条命令全部 exit 0，0 error，0 warning |
| AC-04 | `uv run pytest tests/integration/test_fastapi_api.py -k "health or tasks or runs or comparisons or samples" -v` | `.` | exit 0，全部只读看板、分页过滤、双引擎对比与样本接口断言 PASS |
| AC-05 | `uv run pytest tests/integration/test_fastapi_api.py -k "infer or error or cors or openapi" -v ; uv run pytest -v` | `.` | exit 0，上传推理、400/404/409/413/415/422 错误信封、CORS、OpenAPI 及全仓测试套件 100% PASS |
| AC-06 | 启动受控子进程 `uv run dnn serve --host 127.0.0.1 --port 18080` 并运行 `uv run python` 调用 `httpx` 请求 `/api/v1/health`、`/api/openapi.json`、`/api/v1/comparisons/latest`、`/api/v1/infer` 后在 `finally` 终止服务进程 | `.` | 真实 HTTP 响应全部为 200 OK，JSON 字段完整，子进程正常退出无端口残留 |
| AC-07 | CEO 审阅 `Acceptance.md` 事实表、OpenAPI 路由列表与实际响应输出（或本地运行 `uv run dnn serve` 浏览器访问 `http://127.0.0.1:8000/api/docs`） | `.` | CEO 确认 REST 契约规范完备，满足 `GD-2026-0003` 前端接入标准 |

## 11. Risks
| 风险 | 影响 | 概率 | 缓解 |
| --- | --- | --- | --- |
| 动态路由 `/comparisons/{comparison_group_id}` 抢先匹配 `/comparisons/latest` 导致 404 | 中（前端默认对比看板加载失败） | 低 | 第 5.4.6 节已将 `/comparisons/latest` 严格声明在动态路由之前，并在 `AC-04` 集成测试显式覆盖 `/api/v1/comparisons/latest`。 |
| `InferenceService` 对不存在的 `run_id` 抛 `ValidationError` 被误映射为 `422` 而非 `404` | 中（REST 语义不准确） | 低 | 第 5.4.6 节 `POST /api/v1/infer` 先通过 `experiment_service.get_run` 显式核验运行存在性并抛 `ApiNotFoundError`（404），再委托 `InferenceService` 执行推理。 |
| 超大恶意上传耗尽内存或 `UploadFile` 临时句柄在 Windows 下未及时关闭 | 中（内存峰值或临时文件残留） | 低 | 采用 `await file.read(max_upload_bytes + 1)` 有界读取（5 MB 上限，超限立即 413），并在 `finally` 中强制 `await file.close()`。 |
| 真实 TCP 服务烟雾测试异常中断导致 `uvicorn` 后台僵尸进程锁死端口 | 中（阻塞 Watchdog 复测） | 中 | 第 8 章强制使用 Python `subprocess.Popen` + `try...finally` `terminate()/kill()` 模式，严禁启动无超时的裸守护命令。 |
| Worker 在 `Planned Writes` 使用花括号简写触发 Watchdog 未计划路径 WARN | 低（审计噪音） | 中 | 第 8 章已明确规定逐行枚举每个新建文件的完整相对路径。 |

## 12. Rollback
- **基线坐标**：分支 `main`，Base Commit `9100850d5ef2c7b034cb3a88e66cae4f3d0f0d34`（保留工作流文件 `AgentContext/ProjectBoard.md` 与 `AgentContext/Tasks/GD-2026-0002/`）。
- **精确无损回滚步骤（不覆盖用户未提交工作流文件）**：
  1. 恢复本单修改的已跟踪文件：
     `git checkout -- pyproject.toml uv.lock src/deep_neural_network/domain/ports.py src/deep_neural_network/infra/sqlite_repo.py src/deep_neural_network/application/experiment_service.py src/deep_neural_network/interfaces/container.py src/deep_neural_network/interfaces/cli.py AgentContext/BuildAndTest.md`
  2. 删除本单新建的 API 目录与集成测试文件（PowerShell）：
     `Remove-Item -Recurse -Force -ErrorAction SilentlyContinue src/deep_neural_network/interfaces/api, tests/integration/test_fastapi_api.py`
  3. 同步虚拟环境并验证回滚基线：`uv sync --frozen` 与 `uv run pytest -v`（期望恢复至 Phase 1A `29 passed`）及 `python scripts/workflow-cli.py doctor .`。

## 13. Open Questions
- **阻塞问题**：无（数据表、领域实体、依赖范围与 10 条 `/api/v1/*` 路由基准代码均已完整闭环）。
- **非阻塞假设 1（OpenAPI 文档挂载路径）**：已将 Swagger UI 与 OpenAPI JSON 分别固定在 `/api/docs`、`/api/redoc`、`/api/openapi.json`（与 `/api/v1/*` 共享 `/api` 前缀），以便后续 `GD-2026-0003` Vite 开发服务器只需配置单一 `/api -> http://127.0.0.1:8000` 代理规则即可无缝转发全部接口与文档。
- **非阻塞假设 2（单图上传大小上限）**：默认锁定为 `5 MB`（`DNN_MAX_UPLOAD_BYTES=5242880`），足以覆盖手机拍摄或网页下载的常见 PNG/JPEG 人脸图，同时防止超大文件阻塞内存；如需调整可通过环境变量无代码改动覆盖。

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
