# TASK BRIEF — Phase 1：统一核心神经网络框架 + 作业 1 浅层人脸识别 + 全栈展示平台

Task ID: GD-2026-0001
Workflow Version: v4.0
Project Profile: core@4.0.0 + generic@4.0.0
Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
Project / Engine / Tool Version: Deep-Neural-Network / Python 3.13.9 (uv 0.11.19) + Node.js v24.15.0 + SQLite 3.50.4 (builtin)

Task Level: L2（初判：新建全栈核心框架与双版本浅层人脸识别模块，需预留 Phase 2 扩展架构）    Risk Level: R1（初判：全新空仓起步，无存量线上破坏风险，但涉及前后端接口契约与环境依赖装配）

1. 我想实现什么（Objective）
   完成项目 **Phase 1 代码交付**：在 `Deep-Neural-Network` 仓库中构建一套面向对外展示的高质量统一核心神经网络实验框架（预留 Phase 2 深层图像识别扩展槽），并端到端实现 **作业 1（浅层人脸识别网络）** 的 **NumPy 纯手写浅层网络 + PyTorch 工程版双实现对照**，配套 **CLI 训练评测入库（SQLite）+ FastAPI 后端 + React/Vite 前端高质感展示与实时上传推理平台**。

2. 为什么需要它（Background）
   - 课程作业 1（`docs/assignments/assgts_1.md`）要求构建浅层人脸识别网络，从标准数据库中随机选出 10–15 人作为样本库、随机选择 5–10 人测试并统计识别率，提交程序代码、实验过程说明及结果分析。
   - 后续课程作业 2（`docs/assignments/assgts_2.md`）将在本次核心代码底座上扩展为深层网络图像识别（动物/车/建筑物，自建网络结构与同类方法对比）。
   - 项目将对外作为开源/作品集项目展示，CEO 明确要求架构规范、代码质量高、视觉与交互具工业级作品集质感，拒绝敷衍式单脚本实现。

3. 当前行为与问题（Current Behavior / Problem）
   - 仓库当前为初始化状态（分支 `main`，commit `bb13acf`），仅包含 Agent Workflow Kit v4.0 骨架文件与两份作业说明文档（`docs/assignments/assgts_1.md`、`docs/assignments/assgts_2.md`），尚无任何业务源码、前后端工程或测试代码。
   - 本机环境尚未安装项目级 ML/Web/QA 依赖（仅具备基础运行时与少量全局包，详见第 6、8 节）。

4. 期望行为（Expected Behavior）
   - **两阶段渐进闭环（本次仅做 Phase 1）**：
     - 核心 ML 引擎具备清晰抽象与插件化任务/模型注册机制，使 Phase 2 接入作业 2（深层图像识别）时无需推翻核心框架、数据库表结构或前后端基础协议。
   - **作业 1 浅层人脸识别双实现对照**：
     - 同时实现 **NumPy 纯手写浅层神经网络**（展现前向传播、反向传播、梯度更新等底层原理）与 **PyTorch 工程版浅层神经网络**，可在同一标准数据集与统一随机划分下横向对比识别率、收敛曲线、耗时与混淆矩阵。
     - 支持按作业 1 要求从公开标准人脸库随机抽取 10–15 人作为样本库、随机抽取 5–10 人测试并统计识别率，且支持固定随机种子以保证实验可复现。
   - **统一数据策略**：
     - 默认直接采用公开标准人脸数据集（如 Olivetti Faces / LFW 等，具体选型交 Planner 拍板）作为训练、测试与演示数据；同时支持离线模式/本地目录规范，以便在无外网或切换不同公开数据集时一键切换。
   - **CLI 训评入库 + Web 高质感展示台**：
     - 训练与评测通过 CLI 执行，运行配置、指标、混淆矩阵、模型产物元信息自动持久化至 SQLite。
     - FastAPI 后端提供只读实验看板查询接口、模型/任务元数据接口、以及上传单张人脸图片进行实时推理的接口。
     - React + Vite 前端提供作品集级交互展示：实验看板（识别率 / 混淆矩阵 / NumPy vs PyTorch 多模型对比）、上传图片实时推理（Top-K 置信度与预处理预览）、模型与任务扩展视图（为 Phase 2 预留清晰入口）。

5. 非目标（Non-goals）
   - 本次**不做**视频演示录制、PPT/实验报告成品撰写与提交打包（延后完成）。
   - **不做**同学照片或自建线下样本采集（CEO 明确以公开标准人脸库训练演示）。
   - Phase 1 **不实装**作业 2（深层图像识别）的模型训练与业务代码，仅预留扩展接口与数据结构。
   - Phase 1 **不做**前端在线触发训练、后台重型异步任务队列、WebSocket 实时训练日志流或前端在线样本标注管理。
   - 未经 CEO 明确授权，**不执行** `git commit` / `merge` / `push` / `tag` / `reset`。

6. 已知约束（技术 / 性能 / 平台版本 / 必须保持不变的行为）
   - **硬件与系统（VERIFIED）**：Windows 11 Home CN (10.0.26100)、AMD Ryzen 9 7940H (8C/16T)、15.2 GB RAM、NVIDIA GeForce RTX 4060 Laptop GPU (8 GB VRAM，驱动 610.74，支持至 CUDA 13.3)。
   - **运行时（VERIFIED）**：Python 3.13.9 (`T:\Python\python.exe`)、`uv 0.11.19`、`pip 26.1.2`、SQLite 3.50.4（Python 内置）、Node.js v24.15.0、Git 2.54.0；无 Conda，无本地 `nvcc`（PyTorch 官方 CUDA wheel 自带运行时，通常无需安装系统级 CUDA Toolkit）。
   - **依赖隔离**：所有 Python 依赖须安装在项目独立虚拟环境（如 `uv` 管理的 `.venv`）中，不污染全局 Python；Planner 需评估 PyTorch/OpenCV 等在 Python 3.12 vs 3.13 下的兼容性并在 Plan 中锁定。
   - **角色-模型纪律**：严格遵循 `AgentContext/RoleModelPolicy.md`（全 Agent 模式、独立会话隔离）与 `AGENTS.md` v4.0 托管规则。
   - **工作流边界**：不可破坏 `.agents/`、`scripts/workflow-cli.py` 及 `AgentContext/WorkflowLock.toml` 托管完整性。

7. 相关模块与文件（若已知，标注证据状态）
   - `docs/assignments/assgts_1.md`（VERIFIED）— 作业 1 要求原文
   - `docs/assignments/assgts_2.md`（VERIFIED）— 作业 2 要求原文（Phase 2 扩展依据）
   - `AgentContext/RoleModelPolicy.md`（VERIFIED）— 本项目角色-模型运行规则
   - `AgentContext/WorkflowProfile.toml`（VERIFIED）— 项目 Profile 配置（`python_package = "deep_neural_network"`）
   - `AgentContext/ProjectBoard.md`（VERIFIED）— 唯一任务台账

8. 已观察到的错误与机器证据
   - 本机环境体检（2026-12-08，只读检查，未安装依赖）：
     - `nvidia-smi`：RTX 4060 Laptop GPU (8188 MiB)，Driver 610.74，CUDA UMD 13.3（退出码 0）。
     - `nvcc --version`：未安装（`nvcc not found`）。
     - 全局 Python 3.13.9 已装：`numpy 2.4.2`、`scipy 1.17.1`、`PIL 12.0.0`、`pandas 3.0.3`、`uvicorn 0.49.0`、`pydantic 2.13.4`；未装：`torch`、`torchvision`、`scikit-learn`、`cv2`、`matplotlib`、`fastapi`、`pytest`、`ruff`、`mypy`。
     - `python scripts/workflow-cli.py status .`：`clean=35 modified=0 missing=0 invalid=0`（退出码 0）。

9. 验收方式（我如何判断完成）
   - 具体 V0–V5 门禁命令与 AC 列表由 Planner 在 `Plan-v01.md` 中结合代码结构正式定义，核心验收方向包括：
     1. 核心框架单元测试 + NumPy/PyTorch 双实现训练与评测 CLI 端到端跑通（含标准库默认模式与离线/统一目录切换模式）并正确写入 SQLite。
     2. FastAPI 后端 API 测试通过（实验查询、对比数据、图片上传实时推理）。
     3. React/Vite 前端构建（`build` / 类型检查）通过，且前后端联调可实际展示实验看板与实时推理结果。
     4. 代码质量门禁（如 `ruff` / `mypy` / `pytest`）与独立 Watchdog 审查通过。

10. 其他说明与不确定事项
    - 具体的目录分层、SQLite Schema、特征预处理方案（如灰度/对齐/PCA/HOG）、NumPy 与 PyTorch 浅层网络具体结构、公开人脸库首选（Olivetti vs LFW 等）、前端 UI 技术细节（Tailwind / 组件库 / 图表库）均留待 **Planner（Gemini 4 Carbon）** 在 `Plan-v01.md` 中给出架构方案并交 CEO 审批。
    - 由于本任务为全新项目起步，建议 Planner 视复杂度拆分里程碑或子任务（如底座+算法 / 后端+SQLite / 前端展示台）以便 Worker 分步稳健施工与 Watchdog 精准验收。
