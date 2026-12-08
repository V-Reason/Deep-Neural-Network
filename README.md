<!-- BEGIN AGENT_WORKFLOW_KIT:generic:generic -->
# Generic Project

本仓库使用 Agent Workflow Kit v4.0。

先运行：

```bash
python scripts/workflow-cli.py doctor .
```

任务入口与批准凭证位于 `AgentContext/`。
<!-- END AGENT_WORKFLOW_KIT:generic:generic -->

# Deep Neural Network Studio

面向神经网络原理验证与工业级全栈展示的统一视觉实验平台。当前已完成 **Phase 1（作业 1：浅层人脸识别双引擎对照 + FastAPI 后端 + React/Vite 前端工作台）**，并已为 **Phase 2（作业 2：深层视觉图像分类 `assgts_2_deep_vision`）** 预留统一任务注册与仓储扩展槽。

## 核心特性

- **纯手写 NumPy vs PyTorch 同基准对照**：严格复现作业 1 抽样协议（10–15 人 Gallery 样本库 / 5–10 人随机留出 Probe 测试集）与训练集零泄漏 Z-score / 确定性符号对齐 SVD-PCA 特征工程；手写 NumPy MLP 解析反向传播通过有限差分数值梯度验证（相对误差 `< 1e-6`），与 PyTorch 同构网络横向对比识别率、Macro-F1、收敛轨迹与训练耗时。
- **四层单向洁净架构**：`interfaces -> application -> domain <- infra`，`domain/` 仅依赖 Python 标准库与 `numpy`，依赖方向由 `tests/unit/test_architecture_boundaries.py` AST 静态测试强制门禁。
- **安全持久化与强类型 API**：实验记录持久化至 SQLite WAL（`data/experiments.sqlite3`），模型权重采用 `.npz (allow_pickle=False)` 与 `.pt (weights_only=True)` 并附带聚合 `SHA-256` 完整性校验；FastAPI `/api/v1/*` 提供 10 条强类型路由与统一 `{ error: { code, message, details } }` 错误信封。
- **零重型依赖科研前端工作台**：基于 `React 19 + TypeScript 5.7 (strict) + Vite 6` 与原生 `<svg>` 图表构建，内置深色实验室（Dark Lab）/ 浅色报告态（Light Academic）双主题一键切换，涵盖**双引擎对照看板**、**实时人脸推理实验室（支持双引擎同图并发对比与 `64×64` 预处理预览）**、**实验历史台账**与**总览/Phase 2 扩展槽**四大工作区。

## 仓库目录结构

```text
Deep-Neural-Network/
  src/deep_neural_network/
    domain/           # 纯领域模型、抽象端口、SVD-PCA 与手写 NumPy MLP 核心
    application/      # 作业 1 抽样协议、实验对比编排与单图推理服务
    infra/            # 任务注册表、NumPy/PyTorch 引擎、数据集加载、SHA-256 产物与 SQLite WAL
    interfaces/       # 依赖注入组合根、dnn CLI 与 FastAPI `/api/v1/*` 服务端
  tests/              # 单元测试（AST 边界/数值梯度/抽样）与集成测试（CLI/FastAPI）
  frontend/           # React 19 + TypeScript + Vite 6 双主题科研前端与 Vitest 套件
  docs/assignments/   # 课程作业规格说明书
  AgentContext/       # Agent Workflow Kit v4.0 架构档案与任务审计记录
```

## 快速启动（三步闭环）

### 1. 装配 Python 环境并运行双引擎配对训评入库

```bash
uv sync --frozen

# 使用 Olivetti 标准人脸库（如离线无缓存，可先 export-offline-sample 再用 directory 模式）
uv run dnn compare --dataset-source olivetti --seed 42 --gallery-size 12 --probe-size 8
```

<details>
<summary>完全离线合成样本命令（不依赖外部下载）</summary>

```bash
uv run dnn export-offline-sample --out-dir data/samples/offline_faces --num-subjects 15 --images-per-subject 10 --seed 42
uv run dnn compare --dataset-source directory --data-dir data/samples/offline_faces --seed 42 --gallery-size 12 --probe-size 8
```

</details>

### 2. 启动 FastAPI 后端服务

```bash
uv run dnn serve --host 127.0.0.1 --port 8000
```

后端默认监听 `http://127.0.0.1:8000`（交互式 OpenAPI 文档：`http://127.0.0.1:8000/docs`）。

### 3. 启动 React + Vite 前端工作台

```bash
npm --prefix frontend install
npm --prefix frontend run dev
```

打开浏览器访问 `http://127.0.0.1:5173`，Vite 开发代理会自动将 `/api/*` 转发至后端（默认 `http://127.0.0.1:8000`，可通过环境变量 `DNN_BACKEND_URL` 覆盖）。

## 全栈质量门禁

```bash
# 后端静态检查与全量离线测试
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy src tests
uv run pytest -v

# 前端严格类型检查、离线测试与生产构建
npm --prefix frontend run typecheck
npm --prefix frontend run test
npm --prefix frontend run build
```

## Phase 路线图

- **Phase 1（已完成）**：`assgts_1_shallow_face` (`ACTIVE`) — 浅层人脸识别双引擎对照、CLI + SQLite WAL、FastAPI `/api/v1/*` 与 React/Vite 作品集展示台。
- **Phase 2（规划预留）**：`assgts_2_deep_vision` (`PLANNED`) — 复用现有四层架构、实验对比协议与展示台，扩展动物 / 汽车 / 建筑物 `3×128×128` 深层网络实验。

