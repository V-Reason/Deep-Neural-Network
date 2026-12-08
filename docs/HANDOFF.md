# Agent 交接文档（HANDOFF）— Deep-Neural-Network

> 交接时间：2026-12-08 13:46 (UTC+8)  
> 交接原因：前任 Secretary 会话额度即将耗尽，由新 Agent 无缝接管后续提交与 Phase 2 推进。

---

## 1. 项目总览与当前进度

本项目采用 **Agent Workflow Kit v4.0**（四角色独立会话：`Planner` / `Secretary` / `Worker` / `Watchdog`，详见 `AgentContext/RoleModelPolicy.md`），目标是完成两份神经网络课程作业并打造成对外开源作品集展示平台：

- **作业 1**（`docs/assignments/assgts_1.md`）：浅层人脸识别网络（10–15 人样本库 / 5–10 人测试 / 识别率统计，采用公开标准库 Olivetti Faces + 本地 `directory` 离线双模，不做线下同学照片采集）。
- **作业 2**（`docs/assignments/assgts_2.md`）：深层网络图像识别（动物/车/建筑物，自建网络结构 + 同类方法对比；本次仅做代码，视频演示与报告成品延后）。

### Phase 1（作业 1 + 全栈作品集展示台）已全部验收完成

| Task ID | 里程碑 | 状态 | Git 提交 | 核心成果 |
| --- | --- | --- | --- | --- |
| `GD-2026-0001` | Phase 1A：核心框架 + 作业 1 双引擎 + SQLite + CLI | **ACCEPTED** | `9100850` | 四层单向架构（`domain`/`application`/`infra`/`interfaces`）、NumPy 纯手写浅层 MLP vs PyTorch 同构版、无泄漏 SVD-PCA、SQLite WAL、`dnn` CLI、29/29 离线测试、Phase 2 扩展槽 `assgts_2_deep_vision` (`PLANNED`) |
| `GD-2026-0002` | Phase 1B：FastAPI 只读看板 + 实时推理后端 | **ACCEPTED** | `2e0f179` | `interfaces/api/`（9 条 `GET` + 1 条无状态 `POST /api/v1/infer`）、统一 `ErrorResponseDto`、Vite CORS、OpenAPI 3.1、`dnn serve`、34/34 测试通过 |
| `GD-2026-0003` | Phase 1C：React + TypeScript + Vite 前端 + README | **ACCEPTED（已合入提交）** | *见最新 HEAD* | `frontend/` 四大工作区视图（双引擎对比看板 + SVG 收敛曲线 + 混淆矩阵、实时推理实验室、实验历史台账、总览与 Phase 2 扩展槽）、深浅双主题、`typecheck` + `vitest` (14/14) + `vite build` 全绿、`README.md` 托管块外补齐 |

---

## 2. 接任 Agent 的即时待办（按顺序执行）

1. **Phase 1 已完整闭环并提交**：`GD-2026-0001`、`GD-2026-0002`、`GD-2026-0003` 全部已回写长期上下文并提交至 `main`，当前工作区干净，可直接进入联调体验或开启 Phase 2。
2. **可选本地全栈联调体验（补齐 AC-05/AC-07 实地观感）**：
   ```powershell
   # 1. 若尚未生成实验数据，先跑一次双引擎对比入库
   uv run dnn compare --dataset-source olivetti --seed 42 --gallery-size 12 --probe-size 8
   # 2. 启动 FastAPI 后端（http://127.0.0.1:8000）
   uv run dnn serve --host 127.0.0.1 --port 8000
   # 3. 另开终端启动前端（http://127.0.0.1:5173）
   npm --prefix frontend run dev
   ```
3. **开启 Phase 2（作业 2：深层网络图像识别，预计建单 `GD-2026-0004`）**：
   - 先与 CEO 对齐 2 个关键需求点：
     1. 作业 2 识别对象选择（动物 / 车 / 建筑物）及公开标准数据集选型（如 CIFAR-10 子集 / Stanford Cars / 自定义标准库）+ 是否需要切换 PyTorch CUDA wheel（本机含 **RTX 4060 Laptop 8 GB VRAM**，驱动 610.74 支持至 CUDA 13.3，当前 `.venv` 为 CPU 版 PyTorch）；
     2. 自建深层网络结构定位（如自建轻量 ResNet/ConvNeXt/Attention-CNN）与“同类已有方法对比”基线（如标准 CNN / 迁移学习微调对照）。
   - 复用已有架构与 `assgts_2_deep_vision` 扩展槽：在 `infra/registry.py` 将其由 `PLANNED` 激活为 `ACTIVE`，复用 `ExperimentService` / `SqliteExperimentRepository` / `/api/v1/*` 与 `frontend/` 展示台。

---

## 3. 本机环境与关键约定（已实测 VERIFIED）

- **硬件**：Windows 11 Home CN · Ryzen 9 7940H (8C/16T) · 15.2 GB RAM · **NVIDIA RTX 4060 Laptop GPU (8 GB VRAM, Driver 610.74)**（无本地 `nvcc`）。
- **运行时**：Python `3.13.9`（`uv 0.11.19` 隔离 `.venv`）、SQLite `3.50.4`（内置）、Node.js `v24.15.0`（自带 `npm`）、Git `2.54.0`。
- **高效协作模式（CEO 强烈偏好）**：
  - Planner 直接在 `Plan-vNN.md` 第 5.4 节给出核心基准代码，Worker 负责原样落盘核心骨架 + 外围适配 + 测试与门禁修缮；
  - 所有 `git commit / merge / push` 必须等 CEO 明确授权；
  - 严禁修改 `.agents/`、`scripts/workflow-cli.py`、`AgentContext/WorkflowLock.toml` 及各文件 `AGENT_WORKFLOW_KIT` 托管块内部。

---

## 4. 关键事实源索引

- 任务看板：`AgentContext/ProjectBoard.md`
- 角色与模型策略：`AgentContext/RoleModelPolicy.md`
- 架构与模块：`AgentContext/Architecture.md`、`AgentContext/ModuleMap.md`
- 门禁与构建命令：`AgentContext/BuildAndTest.md`
- 工作流套件待更新记录（跨仓）：`T:\Open-Source\agent-workflow-kit\docs\PendingUpdates.md`
