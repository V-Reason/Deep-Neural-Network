# TASK BRIEF — Phase 1C：React + TypeScript + Vite 作品集展示与实时推理前端（`frontend/**`）

Task ID: GD-2026-0003
Workflow Version: v4.0
Project Profile: core@4.0.0 + generic@4.0.0
Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
Project / Engine / Tool Version: Deep-Neural-Network / Node.js v24.15.0 + React + TypeScript + Vite（对接 FastAPI `/api/v1/*`）

Task Level: L2（初判：新建完整 React + TypeScript + Vite 前端作品集展示工程并对接 10 条 `/api/v1/*` 后端契约，兼具对外展示视觉质感与工程化构建门禁）    Risk Level: R1（初判：独占 `frontend/**` 与 `README.md` 托管块外，零触碰已验收后端 Python 代码）

1. 我想实现什么（Objective）
   作为 Phase 1 三棒计划的 **收官第 3 棒（Phase 1C）**，在已验收的 Phase 1A 核心底座（`9100850`）与 Phase 1B FastAPI 后端（`2e0f179`）之上，在 `frontend/` 目录构建一套 **工业级作品集质感的 React + TypeScript + Vite 展示与实时推理前端**，并在 `README.md` 托管块外补齐项目对外展示与一键启动说明：
   1. **总览与双作业任务视图（Dashboard & Tasks）**：对接 `GET /api/v1/health` 与 `GET /api/v1/tasks`，展示系统健康/数据库运行统计、`assgts_1_shallow_face`（激活态）与 `assgts_2_deep_vision`（Phase 2 扩展槽预留态）卡片；
   2. **双引擎对比看板（NumPy 纯手写 vs PyTorch 工程版）**：对接 `GET /api/v1/comparisons`、`/comparisons/latest`、`/comparisons/{group_id}`，同屏可视化识别率、Macro-F1、训练耗时与加速比（`ComparisonDeltaDto`）、Loss/Accuracy 收敛曲线对比；
   3. **实验记录列表与单次运行深度分析（Runs & Run Detail）**：对接 `GET /api/v1/runs` 与 `GET /api/v1/runs/{run_id}`，支持按任务/引擎/数据源筛选与分页，查看单次运行完整超参、抽样协议（10–15 / 5–10）、收敛曲线、混淆矩阵热力图与逐人准确率；
   4. **实时人脸推理实验室（Inference Playground）**：对接 `GET /api/v1/samples`、`/samples/{sample_id}/image` 与 `POST /api/v1/infer`，支持 **一键点击内置标准测试人脸** 或 **拖拽/上传本地人脸图片**，选择目标引擎或特定 `run_id`，实时展示 Top-K 置信度排行、`64×64` 预处理预览图对比与耗时指标，并优雅呈现统一错误信封（`ErrorResponseDto`）。

2. 为什么需要它（Background）
   - 本项目将用于课程作业 1/2 演示与对外开源作品集展示，CEO 明确要求具备工业级作品集视觉质感与清晰工程架构，而非粗糙的原型页面。
   - Phase 1B（`GD-2026-0002`）已完整落地 10 条 `/api/v1/*` 强类型 REST 路由、OpenAPI 3.1 契约及 Vite 默认端口 CORS 白名单，前端可直接零返工对接。

3. 当前行为与问题（Current Behavior / Problem）
   - 仓库当前处于 `main` 分支 `2e0f1799711b4c17d6c27500d31548684c797a70`（干净工作区，`34 passed`）。
   - 仓库尚无 `frontend/` 目录；`README.md` 仅包含工作流托管块，缺少面向访客与评审的项目架构图、CLI 训评命令与前后端联调启动指南。

4. 期望行为（Expected Behavior）
   - **纯前端独占目录与零后端破坏**：全部前端源码、配置与依赖锁定位于 `frontend/` 下；不修改 `src/deep_neural_network/**` 与 `tests/**` 已验收后端代码。
   - **视觉与交互作品集级质感**：
     - 现代、克制、数据可视化清晰的科研/工程面板设计（含响应式布局、清晰的加载态/空数据态/错误信封提示态）；
     - 收敛曲线与混淆矩阵可视化清晰易读，可直接用于后续演示录屏与截图展示；
     - 支持通过 Vite 代理或 `VITE_API_BASE_URL` 环境变量无缝对接本地 `http://127.0.0.1:8000` FastAPI 服务。
   - **严格类型与自动化构建门禁**：TypeScript 严格模式类型检查（`tsc --noEmit`）、生产构建（`vite build`）以及必要的前端单元测试/API 客户端契约测试全绿，相关命令登记至 `AgentContext/BuildAndTest.md`。
   - **项目 `README.md` 完善（托管块外）**：在 `README.md` 的 `AGENT_WORKFLOW_KIT` 托管块外部补充简洁专业的项目介绍、双阶段路线图、快速开始（CLI 训评 + `dnn serve` + `frontend` 启动）。

5. 非目标（Non-goals）
   - 本单**不修改**任何 Python 后端源码（`src/deep_neural_network/**`、`pyproject.toml`、`uv.lock`、`tests/**`）。
   - 本单**不实现**前端触发模型训练、在线样本上传标注、用户登录鉴权或 WebSocket 实时日志流。
   - 本单**不实装** Phase 2 作业 2（深层图像识别）业务页面逻辑，仅在任务视图优雅呈现 `assgts_2_deep_vision`（`PLANNED`）扩展槽卡片。
   - 未经 CEO 明确授权不执行 `git commit / merge / push / tag / reset`。

6. 已知约束（技术 / 性能 / 平台版本 / 必须保持不变的行为）
   - **本机运行时（VERIFIED）**：Windows 11 x86_64、Node.js `v24.15.0`（自带 `npm`）、Python 3.13.9 (`uv 0.11.19`)。
   - **后端 API 契约（VERIFIED）**：严格对齐 `src/deep_neural_network/interfaces/api/schemas.py` 与 `routes.py` 暴露的 10 条 `/api/v1/*` 接口与 `ErrorResponseDto` 结构。
   - **依赖管理（Protected Change）**：`frontend/package.json` 引入的 React/Vite/TS/样式/图表依赖须由 Planner 精简锁定并在 Plan 中显式列明供 CEO 审批；`.gitignore` 已包含 `node_modules/` 与 `dist/`（需确认 `frontend/node_modules/` 与 `frontend/dist/` 均被忽略且不误触 `.gitignore` 托管块）。
   - **工作流保护**：严禁修改 `README.md` 中 `AGENT_WORKFLOW_KIT` 托管块内部内容；严禁触碰 `AgentContext/` 长期档案正文（仅允许按边界更新 `AgentContext/BuildAndTest.md`）。
   - **协作模式（CEO 偏好）**：延续 `GD-2026-0001` 与 `GD-2026-0002` 的成功经验，鼓励 Planner 在 `Plan-v01.md` 中给出前端信息架构、TypeScript API 契约类型与核心页面/组件基准代码，交由 Worker 落盘、补齐测试与构建验证。

7. 相关模块与文件（若已知，标注证据状态）
   - `src/deep_neural_network/interfaces/api/schemas.py`（VERIFIED）— 后端全部 Pydantic DTO 定义（前端 TS 类型唯一事实源）
   - `src/deep_neural_network/interfaces/api/routes.py`（VERIFIED）— 10 条 `/api/v1/*` 路由定义
   - `src/deep_neural_network/interfaces/api/errors.py`（VERIFIED）— 统一错误信封与 HTTP 状态码映射
   - `src/deep_neural_network/interfaces/api/settings.py`（VERIFIED）— 默认 CORS 白名单配置
   - `AgentContext/Architecture.md`（VERIFIED）— Phase 1A+1B 架构现状
   - `AgentContext/BuildAndTest.md`（VERIFIED）— 现有后端与 CLI 门禁命令

8. 已观察到的错误与机器证据
   - 基线提交 `2e0f1799711b4c17d6c27500d31548684c797a70` 工作区干净；Phase 1B 验收时 `uv run pytest -v` 34/34 PASSED，`dnn serve` 真实回环 TCP 烟雾验证 10 条路由全部 HTTP 200（证据：`AgentContext/Tasks/GD-2026-0002/Acceptance.md`）。

9. 验收方式（我如何判断完成）
   - 具体 V0–V5 门禁与 AC 列表由 Planner 在 `Plan-v01.md` 中定义，核心验收方向包括：
     1. `frontend/` 依赖安装、TypeScript 类型检查（`tsc --noEmit`）、生产构建（`vite build`）与前端自动化测试（如 Vitest）全绿；
     2. 后端原有 `ruff` / `mypy` / `pytest`（34/34）与 `workflow-cli.py doctor .` / `status .` 持续 0 回归；
     3. 本地联调验证（启动 `dnn serve` + 前端开发/预览服务，核验看板、双引擎对比、运行详情、混淆矩阵、内置样本与实时推理全链路正常），并保留 CEO 人工视觉终审 AC。

10. 其他说明与不确定事项
    - 前端样式方案（如 Tailwind CSS vs CSS Modules）、轻量图表方案（纯 SVG 自定义科研图表 vs ECharts/Recharts）、测试框架（Vitest）及视觉配色风格均交由 **Planner（Gemini 4 Carbon）** 在 `Plan-v01.md` 中权衡锁定。
    - 提醒后续 Worker：在 `ExecutionReport` 的 `Planned Writes` 中逐行写出显式路径（避免花括号简写或未匹配的反引号格式）。
