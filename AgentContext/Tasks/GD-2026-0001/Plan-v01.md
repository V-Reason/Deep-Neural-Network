# AI ENGINEERING TASK SPECIFICATION — GD-2026-0001 (Plan-v01)

## 0. Metadata
- Task ID: GD-2026-0001
- Plan Version: v01
- Status: DRAFT
- Workflow Version: v4.0
- Project Profile: core@4.0.0 + generic@4.0.0
- Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
- Task Level: L2
- Risk Level: R1
- Project / Engine / Platform: Deep-Neural-Network / Python 3.13.9 (uv 0.11.19) + SQLite 3.50.4 (builtin) / Windows 11 x86_64
- Branch / Base Commit: main / bb13acf407ee40428f1ccbd3c9db70273f0be1b5
- Planner: Gemini 4 Carbon + Agent 模式 + high 档位
- Worker: Gemini 4 Hydrogen + Agent 模式 + high 档位
- Watchdog: 独立 Antigravity 会话 + Gemini 4 Hydrogen + medium 档位
- Context: 00-ContextManifest.md (commit bb13acf407ee40428f1ccbd3c9db70273f0be1b5)
- Computer-Use Authorization: NONE
- Execution Attempt Cap: A01-A03
- Created At: 2026-12-08 11:38 (UTC+8)

## 1. Objective
作为项目 **Phase 1 全栈计划的首棒里程碑（Phase 1A：核心底座 + 作业 1 双引擎算法 + SQLite 训评入库与 CLI 闭环）**，在 `Deep-Neural-Network` 仓库从零建立严格四层单向依赖的 Python 3.13 核心神经网络实验框架（`deep_neural_network`），预留 Phase 2（作业 2 深层网络图像识别）注册契约与通用 SQLite Schema，并端到端交付课程作业 1（浅层人脸识别网络）：

1. **隔离环境与工程门禁装配**：通过 `uv` 建立项目独立 `.venv`（Python 3.13.9），装配 `ruff`、`mypy`、`pytest` 与 `dnn` CLI 入口，并将全部经实测验证的机器门禁命令正式登记至 `AgentContext/BuildAndTest.md`。
2. **统一核心框架与 Phase 2 扩展槽**：实现 `domain -> application <- infra <- interfaces` 四层架构；在任务与引擎注册表中同时注册激活态 `assgts_1_shallow_face` 与预留态 `assgts_2_deep_vision`（Phase 2 深层图像识别契约描述符）。
3. **作业 1 标准/离线双模数据与可复现随机抽样引擎**：默认支持 AT&T Olivetti Faces 标准人脸库（40 人 × 10 张 `64×64` 灰度人脸，带本地 `.npz` 缓存）及本地目录离线模式（`<subject_id>/*.png` + 确定性离线样本集导出子命令）；严格实现作业 1“随机选出 10–15 人作为样本库（Gallery）、随机选择 5–10 人测试（Probe）并统计识别率”的可复现抽样与零数据泄漏分层留出划分协议。
4. **NumPy 纯手写浅层网络 vs PyTorch 工程版双实现对照**：
   - 纯手写 NumPy 浅层 MLP：显式实现 `64×64` 灰度归一化、无泄漏 Z-score 与确定性符号对齐 SVD-PCA（Eigenfaces）特征提取、前向传播（ReLU / Tanh / Sigmoid + 数值稳定 Softmax）、交叉熵 + L2 正则损失、解析反向传播梯度（提供与有限差分数值梯度相对误差 `< 1e-6` 的校验接口）、小批量 `sgd_momentum` / `adam` 更新与 `.npz`（`allow_pickle=False`）安全持久化。
   - PyTorch 工程版浅层 MLP：采用与 NumPy 版严格同构的网络拓扑与优化超参，支持 `auto / cpu / cuda` 设备策略与 `.pt`（`weights_only=True`）安全持久化。
5. **CLI 训评对比、SQLite 持久化与单图推理闭环**：通过 `uv run dnn compare` 在同一随机种子、同一样本库/测试集划分与同一预处理器下完成 NumPy 与 PyTorch 配对训练评测，自动将超参、逐轮收敛曲线、$K \times K$ 混淆矩阵、逐人召回率、耗时与产物 SHA-256 写入 `data/experiments.sqlite3`，并支持 `uv run dnn infer --image <path>` 输出单张人脸 Top-K 置信度与 `64×64` 预处理预览 PNG（Base64），直接为后续子任务 `GD-2026-0002`（FastAPI 后端）与 `GD-2026-0003`（React/Vite 展示台）提供零返工数据底座。

## 2. Non-goals
- **本单（GD-2026-0001 / Phase 1A）不实装 FastAPI HTTP 路由与 Web 服务进程**：后端 REST API（`/api/v1/*`）拆分为紧随其后的独立子任务 `GD-2026-0002`（Phase 1B），本单严禁写入 `src/deep_neural_network/interfaces/api/**` 且不提前引入 `fastapi` / `python-multipart` / `httpx` 依赖。
- **本单不实装 React/Vite 前端工程**：前端高质感展示台与上传推理交互界面拆分为独立子任务 `GD-2026-0003`（Phase 1C），本单严禁创建 `frontend/**`。
- **不实装 Phase 2（作业 2 深层网络图像识别）的卷积模型与训练逻辑**：本单仅在注册表与 SQLite Schema 中预留 `assgts_2_deep_vision` 契约描述符与兼容表结构。
- **不引入 `opencv-python`（`cv2`）或 `torchvision`**：图像灰度化与重采样统一采用轻量 `Pillow` + `NumPy`，避免重型 C++ 动态库体积膨胀与跨平台二进制隐患。
- **不做前端在线触发训练、后台异步队列、WebSocket 日志流、同学线下照片采集、演示视频录制或课程实验报告成品排版**。
- **不破坏工作流托管完整性与未授权 Git 写操作**：严禁改动 `AGENTS.md`、`.gitignore`、`.gitattributes`、`README.md` 的托管块内部内容，严禁改写 `AgentContext/Architecture.md` 等长期上下文正文，未经 CEO 明确授权不执行 `git commit / merge / push / tag / reset`。

## 3. Current State
- **VERIFIED**（Git 与工作流基线）：仓库当前位于分支 `main`，HEAD 为 `bb13acf407ee40428f1ccbd3c9db70273f0be1b5`；运行 `python scripts/workflow-cli.py doctor .` 返回 `✓ doctor OK`（退出码 0）。任务清单 `AgentContext/Tasks/GD-2026-0001/00-ContextManifest.md` 已锁定同一 Base Commit 与 Profile Hash `sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86`（`core@4.0.0 + generic@4.0.0`）。
- **VERIFIED**（暂存上下文映射现状）：`FeedDrop/` 已暂存 8 份基线文件，与原路径一致且当前均处于新仓种子模板态：
  - `L1-ProjectOverview.md` -> `AgentContext/ProjectOverview.md`（目标平台与技术栈为占位模板）
  - `L1-CodingStandards.md` -> `AgentContext/CodingStandards.md`（最小改动、禁删断言、禁吞异常、Protected Change 需重审）
  - `L1-BuildAndTest.md` -> `AgentContext/BuildAndTest.md`（目前仅登记 `python scripts/workflow-cli.py doctor .`，注明真实构建测试命令须在装配后填写）
  - `L2-ProjectBoard.md` -> `AgentContext/ProjectBoard.md`（登记 `GD-2026-0001` 为 `L2 / STAGING`）
  - `L2-Architecture.md` -> `AgentContext/Architecture.md`（待验收后通过 `ContextUpdateProposal.md` 回写）
  - `L2-ModuleMap.md` -> `AgentContext/ModuleMap.md`（待验收后回写）
  - `L2-Dependencies.md` -> `AgentContext/Dependencies.md`（当前为空表）
  - `L3-git-recent-context.txt` -> `git:recent`（仅含 `eff5d59` LICENSE 与 `bb13acf` 套件装配两次提交，业务源码为 0）
- **VERIFIED**（工作区未跟踪策略文件事实）：`git status --short` 实测显示除工作流豁免路径（`AgentContext/ProjectBoard.md`、`AgentContext/Tasks/GD-2026-0001/`）外，工作区存在 CEO/Secretary 在 INTAKE 阶段创建的未跟踪文件 `AgentContext/RoleModelPolicy.md`（实测 SHA-256 为 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`）。由于 `validate_handover.py` 的 `check_diff_scope` 会将未跟踪非豁免文件计为相对 `bb13acf` 的 `CREATE`，本计划将其列入形式写入边界以兼容自动 Diff 审计，同时通过工程铁律与 `AC-01` 哈希门禁强制锁定其字节零改动。
- **VERIFIED**（`.gitignore` 托管块现状）：`.gitignore` 全部 18 行均位于 `# BEGIN AGENT_WORKFLOW_KIT:core:core` 与 `# END AGENT_WORKFLOW_KIT:core:core` 之间，尚未忽略 `.venv/`、`data/`、`.pytest_cache/`、`.mypy_cache/`、`.ruff_cache/`、`*.sqlite3`、`node_modules/`；`scripts/workflow_kit/status.py`（第 38–53 行）证实只要托管块内片段字节不变，在 `# END` 标记之后追加项目忽略规则可保持 `status .` 与 `doctor .` 退出码为 0。
- **VERIFIED**（本机运行时与 Python 解释器）：`uv python list --only-installed` 实测本机唯一已安装解释器为 `cpython-3.13.9-windows-x86_64-none`（`T:\Python\python.exe`），工具链版本为 `uv 0.11.19`、`Node.js v24.15.0`、`npm 11.12.1`，包名由 `AgentContext/WorkflowProfile.toml` 锁定为 `python_package = "deep_neural_network"`。
- **VERIFIED**（两份课程作业需求）：
  - `docs/assignments/assgts_1.md`：构建浅层人脸识别网络，从标准数据库中随机选出 10–15 人作为样本库，随机选择 5–10 人测试，统计识别率。
  - `docs/assignments/assgts_2.md`：基于深层网络完成动物、车或建筑物等图像识别（不少于 20 个样本，自建网络结构并与同类对象已有方法对比）。
- **OBSERVED**（硬件加速环境）：据 `TaskBrief.md` 第 6、8 节体检记录，本机配备 RTX 4060 Laptop GPU（8 GB VRAM，Driver 610.74，CUDA UMD 13.3），无系统级 `nvcc`，全局 Python 尚未安装 `torch`、`scikit-learn`、`pytest`、`ruff`、`mypy`。
- **INFERRED**（外网数据集拉取波动风险）：`sklearn.datasets.fetch_olivetti_faces` 首次运行需访问 Figshare 下载约 1.5 MB 数据包，国内网络环境下可能偶发连接超时；验证与缓解方式为优先检查 `data/cache/olivetti_faces.npz` 本地缓存、支持 `--npz-path` 离线导入及 `--dataset-source directory` 离线目录模式，且自动化 `pytest` 全程使用本地合成离线人脸夹具，零外网依赖。

## 4. Constraints
- **硬约束（语言、包与环境隔离）**：
  - Python 版本锁定 `requires-python = ">=3.12,<3.14"`，在项目 `.venv` 中绑定本机 `Python 3.13.9`；严禁向全局 `T:\Python` 执行 `pip install`。
  - 包目录必须采用 `src/deep_neural_network/` 布局，与 `AgentContext/WorkflowProfile.toml` 中的 `python_package = "deep_neural_network"` 完全一致。
  - 本单（Phase 1A）允许安装的运行时依赖严格限定为：`numpy>=2.1,<3.0`、`pillow>=11.0,<13.0`、`scikit-learn>=1.6,<2.0`、`torch>=2.6,<3.0`；开发依赖严格限定为：`pytest>=8.3,<10.0`、`ruff>=0.9,<1.0`、`mypy>=1.14,<2.0`。其余全部采用 Python 标准库（`sqlite3`、`argparse`、`json`、`hashlib`、`uuid`、`base64`、`io`、`dataclasses`、`pathlib`）。
- **硬约束（分层与单向依赖）**：
  - 严格采用四层结构 `interfaces -> application -> domain` 与 `infra -> application / domain`：
    - `domain` 层仅允许导入 Python 标准库与 `numpy`，零文件、网络、数据库、`torch`、`PIL`、`sklearn` 或时钟副作用。
    - `application` 层仅允许导入 Python 标准库与 `domain`，通过 `typing.Protocol` 端口编排用例，严禁导入 `infra` 或 `interfaces`。
    - `infra` 层实现 `domain.ports` 定义的端口协议（数据集、NumPy/PyTorch 引擎适配器、SQLite 仓储、产物文件存储）。
    - `interfaces` 层（`container.py` 与 `cli.py`）作为唯一组合根装配具体实现。
- **硬约束（安全与生命周期）**：
  - 模型反序列化严禁任意代码执行：NumPy `.npz` 加载必须显式传 `allow_pickle=False`；PyTorch `.pt` 加载必须显式传 `weights_only=True`。
  - SQLite 连接必须使用上下文管理器确定性关闭连接句柄，启用 `PRAGMA foreign_keys = ON` 与 `PRAGMA journal_mode = WAL`。
  - 特征标准化（均值/标准差）与 SVD-PCA 投影矩阵**仅允许在训练集 $X_{\text{train}}$ 上拟合（`fit`）**，严禁将 Probe / Holdout 测试集样本混入 `fit` 造成数据泄漏。
- **硬约束（托管文件与工具隔离）**：
  - `.gitignore` 修改只能在 `# END AGENT_WORKFLOW_KIT:core:core` 之后追加行，托管块内部一字不动。
  - `pyproject.toml` 中的 `ruff`、`mypy`、`pytest` 配置必须显式排除 `AgentContext/` 与 `scripts/`，不得扫描或干扰工作流套件脚本。

## 5. Proposed Design

### 5.1 Phase 1 全栈拓扑拆分方案与批次冲突矩阵
依据 `TaskBrief.md` 第 10 节拆分授权及 `RoleModelPolicy.md`（Worker 为轻量高速模型 `Gemini 4 Hydrogen`），将 Phase 1 拆分为 **3 个强拓扑串行子任务**，确保单次 Worker 会话改动精炼（约 15–20 个文件以内）、边界正交、门禁独立可判：

| 拓扑顺序 | Task ID | 里程碑定位 | 前置依赖 | 核心交付物 | 独占写入主目录 |
| --- | --- | --- | --- | --- | --- |
| **第 1 棒（当前任务）** | `GD-2026-0001` | **Phase 1A**：统一核心底座 + 作业 1 双引擎算法 + SQLite 入库与 CLI | 基线 `bb13acf` | 四层架构、Phase 2 扩展契约、Olivetti/离线数据抽样、手写 NumPy MLP + PyTorch MLP、SQLite 仓储、`dnn` CLI、单测与集成测试 | `pyproject.toml`、`src/deep_neural_network/{domain,application,infra}`、`interfaces/{container,cli}.py`、`tests/**` |
| **第 2 棒（后续登记）** | `GD-2026-0002` | **Phase 1B**：FastAPI 只读看板与实时上传推理后端 | `GD-2026-0001` ACCEPTED | `/api/v1/{health,tasks,runs,comparisons,samples,infer}`、Pydantic v2 HTTP DTO、CORS、`dnn serve`、`TestClient` 接口集成测试 | `src/deep_neural_network/interfaces/api/**`、`tests/integration/test_fastapi_api.py` |
| **第 3 棒（后续登记）** | `GD-2026-0003` | **Phase 1C**：React + TypeScript + Vite 作品集展示与实时推理前端 | `GD-2026-0002` ACCEPTED | 实验总览看板、NumPy vs PyTorch 收敛曲线与混淆矩阵热力图、拖拽上传 + 内置测试集实时推理工作台、Phase 2 扩展蓝图视图 | `frontend/**`、`README.md`（托管块外） |

> 串行共享交接文件（非并行，无并发写冲突）：`AgentContext/BuildAndTest.md`（每棒追加登记已验证门禁命令）、`pyproject.toml` / `uv.lock`（仅在第 2 棒受控追加 `fastapi`、`uvicorn`、`python-multipart`、`httpx`）、`src/deep_neural_network/interfaces/cli.py`（仅在第 2 棒追加 `serve` 子命令）。

### 5.2 关键技术选型决策表（Software Architect 评审）

#### 选型 A：Python 运行时、PyTorch 源与图像处理依赖
| 维度 | 推荐：本机 Python 3.13.9 + PyPI `torch` + `Pillow`/`scikit-learn`（零 OpenCV） | 备选 A：`uv` 下载 Python 3.12 + `opencv-python-headless` | 备选 B：Phase 1 强制绑定 PyTorch 2.8GB CUDA Wheel 索引 |
| --- | --- | --- | --- |
| 方案 | 直接复用本机已装 `Python 3.13.9` 建立 `.venv`；图像灰度缩放用 `Pillow` + `NumPy`；`torch` 走 PyPI 官方 `cp313` Wheel，引擎层内置 `device="auto"`（检测到 CUDA 自动启用） | 联网安装独立 Python 3.12 解释器并引入 OpenCV | 在 `pyproject.toml` 强制配置 `download.pytorch.org/whl/cu126` |
| 收益 | 零额外解释器下载、依赖极简、同步快、无 C++ 动态库冲突，且代码层原生兼容 Phase 2 GPU 加速 | 兼容未发 3.13 Wheel 的陈旧库 | 浅层 MLP 训练也可在 RTX 4060 运行 |
| 成本 | Windows PyPI 默认 `torch` 为 CPU 版（Phase 2 深层网络需 GPU 时再切换 `uv` source） | 增加解释器与 OpenCV 约 150MB 冗余依赖，与 `Pillow` 职责重复 | 百余张 `64×64` 浅层网络 CPU 训练耗时 `< 0.5s`，拉取 2.8GB CUDA 包在网络波动时极易导致安装超时阻塞 |
| 触发阈值与淘汰理由 | **推荐采用**：`torch>=2.6`、`scikit-learn>=1.6`、`Pillow>=11` 均原生支持 `cp313-win_amd64`；最小依赖易审计 | **淘汰**：本机仅装 3.13.9 且无任何 OpenCV 专属算子需求 | **延后至 Phase 2**：浅层模型 GPU 收益可忽略但网络阻塞风险高 10 倍 |

#### 选型 B：作业 1 默认公开标准人脸库与离线策略
| 维度 | 推荐：AT&T Olivetti Faces（默认主库）+ 本地目录契约（离线/扩展双模） | 备选 A：LFW (Labeled Faces in the Wild) 作为默认主库 | 备选 B：第三方手工下载 Yale Faces 压缩包 |
| --- | --- | --- | --- |
| 方案 | 默认通过 `fetch_olivetti_faces` 获取 40 人 × 10 张 `64×64` 对齐灰度人脸并固化缓存至 `data/cache/olivetti_faces.npz`；同时支持 `--dataset-source directory --data-dir <dir>` 读取 `<subject_id>/*.png` 及 `export-offline-sample` 离线测试样本导出 | 默认拉取 >200MB LFW 自然场景非对齐人脸库 | 要求用户手动下载解压外部压缩包 |
| 收益 | 40 类均衡样本完美匹配“随机抽 10–15 人建库、抽 5–10 人测试”；体积仅 ~1.5MB；对齐灰度图非常适合浅层网络原理教学与对比（识别率区分度清晰） | 自然场景背景复杂 | 光照变化明显 |
| 成本 | 受控室内采集，背景变化较小 | 下载极易超时、类别极度长尾失衡、复杂背景噪声会掩盖浅层 MLP 与特征工程原理 | 无法在 CLI 与 Watchdog 中自动化复现 |
| 触发阈值与淘汰理由 | **推荐采用**：兼顾权威公开标准库复现性与 100% 离线目录可扩展性 | **淘汰作为默认库**（用户仍可将其导出为 `directory` 格式自行接入） | **淘汰**：破坏端到端自动化验证 |

### 5.3 四层模块职责、接口契约与数据流

#### 1. `src/deep_neural_network/domain/`（纯领域与数学核心，零 I/O）
- `errors.py`：定义领域异常层级 `DomainError` -> `ValidationError`、`DatasetError`、`ProtocolSamplingError`、`ModelNotTrainedError`、`ArtifactIntegrityError`、`TaskNotActiveError`。
- `models.py`：不可变 `dataclass(frozen=True)` 数据契约：
  - `TaskSpec(task_id, phase, title, status, input_channels, input_height, input_width, supported_engines, description)`：Phase 1 激活 `assgts_1_shallow_face`（`1×64×64`，支持 `("numpy_mlp", "pytorch_mlp")`）；Phase 2 预留 `assgts_2_deep_vision`（`3×128×128`，`status="PLANNED"`，支持 `("pytorch_custom_cnn", "baseline_reference")`）。
  - `RawFaceDataset(dataset_source, dataset_id, images_u8_or_f32, labels, subject_ids)`：形状 `(N, 64, 64)`，`float32` 归一化至 `[0.0, 1.0]`。
  - `SamplingConfig(seed=42, gallery_size=12, probe_size=8, train_ratio=0.7)`：硬校验 `10 <= gallery_size <= 15`、`5 <= probe_size <= min(10, gallery_size)`、`0.5 <= train_ratio <= 0.85`。
  - `SampledSplit`：包含 `class_subject_ids: tuple[str, ...]`（长度 $K = \text{gallery\_size}$，映射本地类别索引 `0..K-1`）、`probe_class_indices: tuple[int, ...]`（长度 $M = \text{probe\_size}$）、`x_train, y_train`（全部 $K$ 人训练子集）、`x_gallery_test, y_gallery_test`（全部 $K$ 人独立留出测试子集）、`x_probe_test, y_probe_test`（仅属于随机抽中 $M$ 位测试人物的留出测试子集，绝不与 `x_train` 重叠）。
  - `FeatureConfig(feature_mode="pca", pca_components=48, whiten=True, eps=1e-6)`。
  - `TrainingConfig(engine="numpy_mlp", hidden_dim=64, activation="relu", optimizer="adam", learning_rate=0.01, weight_decay=1e-3, epochs=250, batch_size=16, seed=42, device="auto")`。
  - `EpochMetric(epoch, train_loss, train_accuracy, eval_loss, eval_accuracy)`、`SubjectMetric(class_index, subject_id, is_probe, precision, recall, f1, support)`、`EvaluationMetrics(probe_accuracy, probe_top3_accuracy, full_gallery_accuracy, macro_f1, confusion_matrix, per_subject_metrics)`。
  - `ExperimentRunRecord`（完整实验持久化记录，与 SQLite 表字段一一映射）与 `InferenceOutput(run_id, task_id, engine, predicted_class_index, predicted_subject_id, confidence, latency_ms, top_k, preprocessed_preview_png_base64)`。
- `preprocessing.py`（纯 NumPy 零泄漏特征工程）：
  - `normalize_face_array(img_2d: np.ndarray) -> np.ndarray`：校验二维数组并输出 `(64, 64)` `float32` $\in [0, 1]$。
  - `FeaturePreprocessor`：
    - `fit(x_train_flat: np.ndarray, config: FeatureConfig) -> PreprocessorState`：仅在 `x_train_flat` `(N_train, 4096)` 上计算逐像素 `mean`、`std`；若 `feature_mode == "pca"`，在标准化矩阵上执行 `np.linalg.svd(x_std, full_matrices=False)`，有效主成分数自动截断为 $C = \min(\text{pca\_components}, N_{\text{train}} - 1, D)$，并执行**确定性符号翻转**（令每列右奇异向量绝对值最大分量为正，消除不同 BLAS 实现的符号不确定性），可选除以 $\sqrt{\text{explained\_variance} + \epsilon}$ 白化。
    - `transform(x_flat: np.ndarray, state: PreprocessorState) -> np.ndarray`：无状态纯函数变换。
- `numpy_mlp_core.py`（纯手写浅层神经网络数学内核，内部使用 `float64` 保障梯度精度）：
  - 拓扑：`Input(D) -> Linear(W1, b1) -> Activation(relu | tanh | sigmoid) -> Linear(W2, b2) -> StableSoftmax(K)`。
  - 权重初始化：固定 `np.random.default_rng(seed)`，`relu` 用 He 正态初始化 $\mathcal{N}(0, \sqrt{2/D_{\text{in}}})$，`tanh/sigmoid` 用 Xavier 正态初始化 $\mathcal{N}(0, \sqrt{2/(D_{\text{in}}+D_{\text{out}})})$，偏置初始化为 0。
  - `compute_loss_and_gradients(params, x, y, activation, weight_decay)`：返回精确交叉熵 + $\frac{\lambda}{2}(\|W_1\|_F^2 + \|W_2\|_F^2)$ 标量损失与解析梯度字典 `{"W1", "b1", "W2", "b2"}`。
  - `numerical_gradient_check(params, x, y, activation, weight_decay, eps=1e-5)`：中心有限差分 $\frac{f(\theta + \epsilon) - f(\theta - \epsilon)}{2\epsilon}$ 计算各参数相对误差，供单元测试严格断言 `< 1e-6`。
  - 优化器步进纯函数：支持 `sgd_momentum`（$\mu=0.9$）与 `adam`（$\beta_1=0.9, \beta_2=0.999, \epsilon=10^{-8}$ 带偏差修正）。
- `ports.py`：定义 `DatasetProvider`、`ImageCodec`、`ClassifierEngine`、`TaskEngineRegistry`、`ExperimentRepository`、`ArtifactStore` 六个 `typing.Protocol` 抽象接口。

#### 2. `src/deep_neural_network/application/`（用例编排层，只依赖 `domain`）
- `sampling.py`：实现 `sample_assignment1_split(dataset: RawFaceDataset, config: SamplingConfig) -> SampledSplit` 及完备评价指标计算器（混淆矩阵 $K \times K$、Top-1 / Top-3 准确率、逐类 Precision/Recall/F1、Macro-F1）。当输入数据集总人数 `< config.gallery_size` 或单人样本数 `< 2` 时抛出明确 `ProtocolSamplingError`。
- `experiment_service.py`：
  - `train_and_evaluate(...) -> ExperimentRunRecord`：加载数据 -> 抽样划分 -> 仅在 `x_train` 拟合 `FeaturePreprocessor` -> 调用引擎训练并采集逐轮 `(train_loss, train_acc, probe_loss, probe_acc)` -> 在 `x_probe_test` 与 `x_gallery_test` 评测并测算单样本平均推理延迟 -> 保存产物与 SHA-256 -> 写入 `ExperimentRepository`。
  - `run_paired_comparison(...) -> tuple[ExperimentRunRecord, ExperimentRunRecord]`：生成共享 `comparison_group_id`，**只执行一次数据抽样与一次 `FeaturePreprocessor.fit`**，将完全相同的特征矩阵与随机种子分别喂给 `numpy_mlp` 与 `pytorch_mlp`，产出严格公平的横向对比记录。
  - 查询服务：`list_tasks()`、`list_runs()`、`get_run()`、`get_comparison_group()`（直接供 CLI 及后续 `GD-2026-0002` FastAPI 复用）。
- `inference_service.py`：
  - `infer_from_bytes(image_bytes: bytes, run_id: str | None = None, engine: str | None = None, top_k: int = 5) -> InferenceOutput`：定位指定 `run_id`（未指定则选最新成功运行）-> 校验产物目录 SHA-256（不匹配即抛 `ArtifactIntegrityError`）-> 通过 `ImageCodec` 将原始图片解码缩放为 `64×64` 灰度矩阵并编码预处理预览 Base64 PNG -> 执行 `FeaturePreprocessor.transform` -> 调用对应引擎 `predict_proba` 输出按置信度降序的 Top-K 结果。

#### 3. `src/deep_neural_network/infra/`（基础设施与双引擎实现）
- `engines/numpy_shallow.py`（`NumpyShallowEngine`）：封装 `domain.numpy_mlp_core` 完成 Epoch 循环，使用 `np.savez_compressed` 读写 `model_weights.npz`（`allow_pickle=False`），计算精确参数量 `W1.size + b1.size + W2.size + b2.size`。
- `engines/pytorch_shallow.py`（`PytorchShallowEngine`）：构建同构 `torch.nn.Module`（`Linear(D_in, H) -> ReLU/Tanh/Sigmoid -> Linear(H, K)`），使用 `torch.Generator().manual_seed(seed)` 控制初始化与批次打乱，优化器对齐 `Adam` / `SGD(momentum=0.9)` 与 `weight_decay`，`device="auto"` 自动探测 `torch.cuda.is_available()`；模型权重使用 `torch.save(model.state_dict(), ...)` 保存，`torch.load(..., map_location="cpu", weights_only=True)` 安全加载。
- `registry.py`（`DefaultTaskEngineRegistry`）：注册 `assgts_1_shallow_face`（关联 `numpy_mlp`、`pytorch_mlp`）与 `assgts_2_deep_vision`（Phase 2 预留描述符，调用实例化时抛出清晰的 `TaskNotActiveError("Phase 2 task assgts_2_deep_vision is reserved for Assignment 2")`）。
- `datasets.py`：
  - `PillowImageCodec`：校验输入字节非空且尺寸合法（拒绝超大恶意分辨率 `> 4096×4096` 或损坏字节流，抛出 `DatasetError`），转灰度 `'L'` 并 `BILINEAR` 缩放至 `64×64`，支持将 `(64, 64)` 矩阵编码回 PNG Base64。
  - `FaceDatasetProvider`：
    - `olivetti` 模式：优先读取 `data/cache/olivetti_faces.npz`；若未命中且传入 `--npz-path` 则校验导入并缓存；否则调用 `sklearn.datasets.fetch_olivetti_faces(data_home=...)`（`n_retries=2`）并固化为 `olivetti_faces.npz`。若外网不可达则抛出含排障指引的 `DatasetError`，绝不静默伪造数据。
    - `directory` 模式：扫描 `<data_dir>/<subject_id>/*.{png,jpg,jpeg,pgm,bmp}`（按目录名与文件名稳定排序），解码为 `(N, 64, 64)`。
    - `export_synthetic_face_directory(out_dir, num_subjects=16, images_per_subject=10, seed=42)`：生成具备不同五官几何参数（脸型椭圆率、眼距、眉倾角、鼻梁长度、嘴弧度）叠加微小姿态平移、光照梯度与高斯噪声的 `64×64` 结构化合成人脸 PNG 目录，专供离线目录模式演练与无外网自动化测试。
- `artifact_store.py`：在 `data/artifacts/<run_id>/` 下管理模型权重文件、`preprocessor.npz`（`allow_pickle=False`）与 `manifest.json`，计算确定性聚合 SHA-256 并在推理加载前强校验。
- `sqlite_repo.py`：管理 `data/experiments.sqlite3`，启动自动执行幂等建表（`schema_migrations`、`tasks`、`experiment_runs`），支持按 `task_id`、`comparison_group_id`、`engine` 查询与同步 `TaskSpec` 注册表元数据。

#### 4. `src/deep_neural_network/interfaces/`（组合根与 CLI）
- `container.py`：`ServiceContainer` 统一装配仓储、产物存储、注册表、编排服务与推理服务。
- `cli.py`（入口命令 `dnn`）：提供 6 个结构化子命令，全部支持 `--format table` 与 `--format json`，异常捕获后向 `stderr` 输出可定位错误信息并以非零退出码返回（不静默吞异常）：
  - `dnn tasks`
  - `dnn export-offline-sample`
  - `dnn train`
  - `dnn compare`
  - `dnn runs` / `dnn show-run`
  - `dnn infer`

## 6. File Scope
### Write Boundaries
- MODIFY `.gitignore`
- MODIFY `AgentContext/BuildAndTest.md`
- CREATE `pyproject.toml`
- CREATE `uv.lock`
- CREATE `.python-version`
- CREATE `src/deep_neural_network/**`
- CREATE `tests/**`
- CREATE `AgentContext/RoleModelPolicy.md`

### Forbidden
- `.agents/**`
- `scripts/workflow-cli.py`
- `scripts/workflow_kit/**`
- `AGENTS.md`
- `.gitattributes`
- `README.md`
- `LICENSE`
- `docs/assignments/**`
- `AgentContext/WorkflowLock.toml`
- `AgentContext/WorkflowProfile.toml`
- `AgentContext/Architecture.md`
- `AgentContext/ModuleMap.md`
- `AgentContext/Dependencies.md`
- `AgentContext/ProjectOverview.md`
- `AgentContext/CodingStandards.md`
- `AgentContext/DecisionLog.md`
- `AgentContext/KnownIssues.md`
- `AgentContext/AgentReadme.md`
- `AgentContext/Tasks/Templates/**`
- `src/deep_neural_network/interfaces/api/**`
- `frontend/**`

### Read Policy
- REPO_READ_ONLY_EXCEPT_SENSITIVE

### Protected Changes
- 修改 `AGENTS.md`、`.gitignore`、`.gitattributes`、`README.md` 中任何 `AGENT_WORKFLOW_KIT` 托管块内部内容必须立即停止并升版重审
- 修改 `AgentContext/RoleModelPolicy.md` 的任何字节（偏离基线 SHA-256 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`）必须立即停止并报告（该路径列入 Write Boundaries 仅用于兼容相对 `bb13acf` 的既有未跟踪基线审计）
- 新增第 4 章锁定范围之外的任何第三方依赖（如 `opencv-python`、`torchvision`、`fastapi`、`sqlalchemy` 等）必须停止并升版重审
- 提前写入 `src/deep_neural_network/interfaces/api/**`（属 `GD-2026-0002`）或 `frontend/**`（属 `GD-2026-0003`）必须停止并升版重审

## 7. Execution Steps
| # | 前置条件 | 路径/位置 | 操作 | 预期结果 | 检查方式 |
| --- | --- | --- | --- | --- | --- |
| 1 | `Plan-v01.md` 已获 CEO 改为 `APPROVED` 且 `ApprovalRecord.md` 校验通过；已切换至独立分支 `ai/GD-2026-0001`（若 CEO 指定在 `main` 施工则遵照批准条件） | `.gitignore`、`pyproject.toml`、`.python-version`、`uv.lock` | 在 `.gitignore` 的 `# END AGENT_WORKFLOW_KIT:core:core` 之后追加 `.venv/`、`data/`、`*.sqlite3*`、`.pytest_cache/`、`.mypy_cache/`、`.ruff_cache/`、`dist/`、`build/`、`*.egg-info/`、`node_modules/`；编写 `pyproject.toml`（锁定包名 `deep-neural-network`、`src/deep_neural_network`、CLI 脚本 `dnn = "deep_neural_network.interfaces.cli:main"`，并排除 `AgentContext` 与 `scripts`）；执行 `uv sync` 建立 `.venv` | `.venv` 与 `uv.lock` 生成，托管块零损坏 | `python scripts/workflow-cli.py doctor .` 与 `uv run python --version` 均退出码 0 |
| 2 | Step 1 环境就绪 | `src/deep_neural_network/domain/` | 实现 `errors.py`、`models.py`、`ports.py`、`preprocessing.py`（64×64 归一化、Z-score、符号对齐 SVD-PCA）与 `numpy_mlp_core.py`（手写前向、交叉熵+L2、解析反向传播、中心有限差分梯度校验、SGD+Momentum / Adam 纯函数） | `domain` 层零外部 I/O 导入且类型完备 | `uv run mypy src/deep_neural_network/domain` 退出码 0 |
| 3 | Step 2 领域核心完成 | `src/deep_neural_network/application/` | 实现 `sampling.py`（10–15 人样本库 + 5–10 人测试集固定种子抽样与混淆矩阵/Macro-F1 计算）、`experiment_service.py`（单模型训评与双引擎同基准配对对比）与 `inference_service.py`（产物校验与单图 Top-K 推理） | `application` 层仅依赖 `domain` | `uv run mypy src/deep_neural_network/application` 退出码 0 |
| 4 | Step 3 用例编排完成 | `src/deep_neural_network/infra/` | 实现 `engines/numpy_shallow.py`、`engines/pytorch_shallow.py`、`registry.py`（注册 `assgts_1_shallow_face` 与预留 `assgts_2_deep_vision`）、`datasets.py`（Olivetti 缓存加载、本地目录加载、Pillow 图像编解码、离线合成样本导出）、`artifact_store.py` 与 `sqlite_repo.py`（WAL + 幂等迁移） | 双引擎、数据集、SQLite 仓储全部通过静态类型检查 | `uv run mypy src/deep_neural_network/infra` 退出码 0 |
| 5 | Step 4 基础设施完成 | `src/deep_neural_network/interfaces/` | 实现唯一组合根 `container.py` 与 `cli.py`（`tasks`、`export-offline-sample`、`train`、`compare`、`runs`、`show-run`、`infer`），支持 `--format table` 与 `--format json` | `uv run dnn --help` 与 `uv run dnn tasks --format json` 正常输出 Phase 1/2 任务槽位 | `uv run dnn tasks --format json` 退出码 0 |
| 6 | Step 5 CLI 可运行 | `tests/` | 编写 `conftest.py`、`tests/unit/test_architecture_boundaries.py`（AST 越层导入审计）、`tests/unit/test_preprocessing_and_sampling.py`、`tests/unit/test_numpy_and_pytorch_engines.py`（含有限差分梯度误差 `< 1e-6`）及 `tests/integration/test_cli_sqlite_pipeline.py`（离线全链路 + 失败路径测试） | 全量单元与集成测试离线独立通过，静态检查全绿 | `uv run ruff check src tests`、`uv run mypy src tests`、`uv run pytest` 全部退出码 0 |
| 7 | Step 6 测试全绿 | `AgentContext/BuildAndTest.md` 与 `data/`（Git 忽略目录） | 将经实测通过的 `ruff`、`mypy`、`pytest` 及 `dnn` 训评验证命令登记至 `AgentContext/BuildAndTest.md`；执行离线目录与 Olivetti 标准库 `uv run dnn compare` 端到端实测并核对 SQLite 入库与 `dnn infer` 推理输出；校验 `RoleModelPolicy.md` 哈希与 Git Diff 边界 | 门禁文档与真实命令 100% 对齐，双引擎实验数据入库可查，零越界改动 | 运行第 10 章全部验证命令并生成 `ExecutionReport-A01.md` |

## 8. Engineering Rules
- **资源与句柄确定性释放**：所有文件读写必须使用 `with Path.open(...)` 或内存字节流；所有 `sqlite3.connect(...)` 必须封装在确保 `conn.close()` 执行的 `contextlib.closing` / `try...finally` 块中（Windows 下未关闭 SQLite 句柄会导致临时目录清理报 `PermissionError` 锁死测试！）。
- **严禁数据泄漏与随机失控**：禁止使用全局可变 `np.random.seed()` 或 `random.seed()`；统一使用显式传递的 `np.random.default_rng(seed)` 与 `torch.Generator().manual_seed(seed)`。`FeaturePreprocessor.fit` 只能接收 `x_train`，单元测试必须显式断言修改 `x_probe_test` 分布不会改变已拟合的 PCA 主成分。
- **错误传播与输入防御**：禁止 `except Exception: pass` 静默吞异常；坏图片、空文件、分辨率超限、`gallery_size` 不在 `[10, 15]`、`probe_size` 不在 `[5, min(10, gallery_size)]`、目录人数不足、产物 SHA-256 篡改等异常均须抛出具体 `DomainError` 子类并在 CLI 映射为清晰错误消息与非零退出码。
- **反序列化零信任**：所有 `np.load` 必须显式指定 `allow_pickle=False`；所有 `torch.load` 必须显式指定 `weights_only=True`。
- **基线文件零触碰**：严禁读取后重写或格式化 `AgentContext/RoleModelPolicy.md`；严禁触碰 `.gitignore` 的 `BEGIN/END AGENT_WORKFLOW_KIT` 托管块内部行；严禁为迎合实现而弱化数值梯度阈值（`< 1e-6`）或跳过断言。

## 9. Acceptance Criteria
| AC | Class | Executor | Criterion | Primary Evidence |
| --- | --- | --- | --- | --- |
| AC-01 | WORKER_AUTOMATABLE | WORKER | 工作流套件与基线完整性门禁：`python scripts/workflow-cli.py doctor .` 与 `python scripts/workflow-cli.py status .` 退出码均为 0（`.gitignore` 托管块无漂移）；`AgentContext/RoleModelPolicy.md` 的 SHA-256 严格等于 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`；`AgentContext/BuildAndTest.md` 已完整登记经实测的 `uv` 静态检查、测试与 CLI 命令。 | COMMAND+EXIT_CODE+HASH+DIFF |
| AC-02 | WORKER_AUTOMATABLE | WORKER | 环境隔离、四层单向依赖与 Phase 2 扩展契约：`uv sync` 在项目 `.venv`（Python 3.13.9）成功装配且未引入 `opencv-python` / `fastapi` 等范围外包；AST 架构边界测试证实 `domain` 零 I/O 与外部框架导入、`application` 零 `infra`/`interfaces` 导入；`uv run dnn tasks --format json` 退出码 0 且同时返回 `assgts_1_shallow_face`（`ACTIVE`）与 `assgts_2_deep_vision`（`PLANNED`）。 | COMMAND+EXIT_CODE+TEST_RESULT+RUNTIME_OUTPUT |
| AC-03 | WORKER_AUTOMATABLE | WORKER | 静态质量与严格类型检查全绿：`uv run ruff check src tests`、`uv run ruff format --check src tests`、`uv run mypy src tests` 全部 0 error / 0 warning，退出码均为 0。 | COMMAND+EXIT_CODE+LOG |
| AC-04 | WORKER_AUTOMATABLE | WORKER | 手写 NumPy 浅层网络解析反向传播与零泄漏特征工程验证：在 `relu`、`tanh`、`sigmoid` 三种激活函数及 L2 正则下，`compute_loss_and_gradients` 解析梯度与中心有限差分数值梯度的相对误差全部 `< 1e-6`；`FeaturePreprocessor`（64x64 归一化 + Z-score + 符号对齐 SVD-PCA）仅在训练集拟合并支持 `allow_pickle=False` 的 `.npz` 无损往返加载（最大绝对误差 `< 1e-6`）。 | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-05 | WORKER_AUTOMATABLE | WORKER | 作业 1 随机抽样协议与标准/离线双数据源契约：采样器严格校验并执行“随机抽取 10-15 人建样本库、从样本库随机抽取 5-10 人构建留出 Probe 测试集且训练/测试样本零重叠”，相同 `seed` 两次运行人物集合与样本索引 100% 一致；支持 `olivetti` 标准库与 `directory` 离线本地目录切换，对人数 `< 10`、越界参数或损坏图像抛出明确领域错误并以非零退出码拒绝。 | COMMAND+EXIT_CODE+TEST_RESULT+RUNTIME_OUTPUT |
| AC-06 | WORKER_AUTOMATABLE | WORKER | NumPy vs PyTorch 同基准配对训评、SQLite 持久化与单图 CLI 推理闭环：`uv run dnn compare` 在同一 `seed`、同一抽样划分与预处理器下完成 `numpy_mlp` 与 `pytorch_mlp` 训练评测（Olivetti 标准库默认配置 `seed=42, gallery_size=12, probe_size=8` 下双引擎 Probe 识别率均 `>= 0.75`；若本机无外网访问 Figshare，须如实记录原始网络错误并在离线目录模式完成同流程闭环验证）；SQLite `experiment_runs` 表持久化共享 `comparison_group_id` 的两条完整记录（含超参、收敛曲线、混淆矩阵、逐人指标与产物 SHA-256）；`uv run dnn infer --format json` 使用保存的 `.npz` 与 `.pt`（`weights_only=True`）对测试人脸输出合法 Top-K 置信度与 Base64 预处理预览图。 | COMMAND+EXIT_CODE+RUNTIME_OUTPUT+HASH |
| AC-07 | WORKER_AUTOMATABLE | WORKER | 全量离线自动化测试套件门禁：在无外网依赖条件下执行 `uv run pytest -v` 全部通过（0 failed，覆盖 AST 架构边界、梯度校验、抽样不变量、双引擎收敛与安全序列化、CLI+SQLite 集成闭环及异常失败路径，且 Windows 下无 SQLite 文件句柄残留锁错误）。 | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-08 | CEO_MANUAL_ACCEPTANCE | CEO | CEO 审阅 `uv run dnn runs --format table` 实验对比汇总、代码分层清晰度及为 `GD-2026-0002` / `GD-2026-0003` 预留的数据与服务接口，确认达到对外开源作品集工程质量与作业 1 实验要求。 | RUNTIME_OUTPUT+OBSERVATION |

## 10. Test Plan
| AC | Command / Action | CWD | Expected |
| --- | --- | --- | --- |
| AC-01 | `python scripts/workflow-cli.py doctor . ; python scripts/workflow-cli.py status . ; (Get-FileHash AgentContext/RoleModelPolicy.md -Algorithm SHA256).Hash.ToLower()` | `.` | `doctor` 与 `status` 均 exit 0 且 `modified=0 missing=0 invalid=0`；输出哈希精确匹配 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20` |
| AC-02 | `uv sync --frozen ; uv run pytest tests/unit/test_architecture_boundaries.py -v ; uv run dnn tasks --format json` | `.` | 全部 exit 0；JSON 包含 `assgts_1_shallow_face`（`ACTIVE`）与 `assgts_2_deep_vision`（`PLANNED`） |
| AC-03 | `uv run ruff check src tests ; uv run ruff format --check src tests ; uv run mypy src tests` | `.` | 3 条命令全部 exit 0，0 error，0 warning |
| AC-04 | `uv run pytest tests/unit/test_numpy_and_pytorch_engines.py -v` | `.` | exit 0；`relu`/`tanh`/`sigmoid` 有限差分梯度相对误差断言 `< 1e-6` 与 `.npz` 往返加载断言全部 PASS |
| AC-05 | `uv run pytest tests/unit/test_preprocessing_and_sampling.py -v` | `.` | exit 0；10-15 人样本库 / 5-10 人测试集抽样复现性、零重叠、零数据泄漏及越界参数拒绝用例全部 PASS |
| AC-06 | `uv run dnn export-offline-sample --out-dir data/samples/offline_faces --num-subjects 15 --images-per-subject 10 --seed 42 ; uv run dnn compare --dataset-source directory --data-dir data/samples/offline_faces --seed 42 --gallery-size 12 --probe-size 8 --format json ; uv run dnn compare --dataset-source olivetti --seed 42 --gallery-size 12 --probe-size 8 --format json ; uv run dnn infer --image data/samples/offline_faces/s00/img_00.png --top-k 5 --format json` | `.` | 离线目录 `compare` 与 `infer` 均 exit 0 并写入 SQLite；`olivetti` 标准库 `compare` 在网络可达时 exit 0 且双引擎 `probe_accuracy >= 0.75`；`infer` 输出含 `top_k` 与非空 `preprocessed_preview_png_base64` |
| AC-07 | `uv run pytest -v` | `.` | exit 0，全量单元与集成测试 100% PASS，无跳过核心断言，无临时目录 `PermissionError` |
| AC-08 | CEO 在终端审阅 `uv run dnn runs --format table` 输出与 `src/deep_neural_network/` 目录分层及 `Acceptance.md` 事实表 | `.` | CEO 确认双实现对照指标清晰、架构满足作品集规范且可无缝推进 `GD-2026-0002` |

## 11. Risks
| 风险 | 影响 | 概率 | 缓解 |
| --- | --- | --- | --- |
| Figshare 外网波动导致 `fetch_olivetti_faces` 首次下载超时 | 中（阻塞在线拉取 Olivetti，但不影响框架与离线模式） | 中 | 1) `pytest` 全量测试 100% 使用本地离线夹具，彻底解耦外网；2) `datasets.py` 优先命中 `data/cache/olivetti_faces.npz` 并支持 `--npz-path` 本地离线导入与 `--dataset-source directory` 目录模式；3) 下载失败如实报错，绝不静默造假。 |
| Windows 下 SQLite 连接未及时释放导致 `pytest` `tmp_path` 清理失败 | 中（集成测试在 Windows 报 `WinError 32`） | 中 | 第 8 章强制所有 SQLite 操作使用 `contextlib.closing(sqlite3.connect(...))` 并在连接关闭前完成事务提交，禁止全局悬挂连接单例。 |
| 小样本（10–15 人 × 7 张训练图）在 4096 维原始像素下过拟合或 SVD 维度越界 | 中（浅层网络测试识别率偏低或矩阵分解报错） | 低 | 默认启用训练集拟合的 SVD-PCA（`pca_components=48` 自动截断至 `min(48, N_train - 1, D)`）+ L2 权重衰减（`weight_decay=1e-3`），同时保留 `raw_zscore` 模式供消融对比。 |
| 修改 `.gitignore` 时误触 `AGENT_WORKFLOW_KIT` 托管块引发 `doctor` 失败 | 高（破坏工作流套件锁校验） | 低 | 严格只在 `# END AGENT_WORKFLOW_KIT:core:core` 之后追加内容，Step 1 与 `AC-01` 立即执行 `workflow-cli.py doctor .` 与 `status .` 双重校验。 |
| 预存未跟踪文件 `AgentContext/RoleModelPolicy.md` 在 Watchdog Diff 审计中误报或被误改 | 中（门禁误判或策略漂移） | 低 | 列入形式 `CREATE` 边界打通 `validate --for watchdog`，并在 `AC-01` 用 SHA-256 哈希精确锁定其原始字节零变更。 |

## 12. Rollback
- **基线坐标**：分支 `main`，Base Commit `bb13acf407ee40428f1ccbd3c9db70273f0be1b5`（同时保留 CEO 预置的未提交工作流文件 `AgentContext/RoleModelPolicy.md`、`AgentContext/ProjectBoard.md` 与 `AgentContext/Tasks/GD-2026-0001/`）。
- **精确无损回滚步骤（绝不使用全仓 `git clean -fd` 或 `git reset --hard` 覆盖用户未提交文件）**：
  1. 恢复受控修改的已跟踪文件：`git checkout -- .gitignore AgentContext/BuildAndTest.md`
  2. 仅删除本单新建的业务代码、配置与虚拟环境目录（PowerShell）：
     `Remove-Item -Recurse -Force -ErrorAction SilentlyContinue pyproject.toml, uv.lock, .python-version, src, tests, data, .venv, .pytest_cache, .mypy_cache, .ruff_cache`
  3. 验证回滚完整性：运行 `python scripts/workflow-cli.py doctor .`（期望 `✓ doctor OK`）并核验 `(Get-FileHash AgentContext/RoleModelPolicy.md -Algorithm SHA256).Hash.ToLower()` 仍为 `710e21bbed68b6b57248ad793d9bd7f3be95d336d67513d5926ca397fd59cf20`。

## 13. Open Questions
- **阻塞问题**：无（目标、技术栈、Python 3.13.9 环境、公开人脸库策略及三棒拆分方案均已闭环，可直接由 CEO 审批）。
- **非阻塞假设 1（Phase 1 三棒拆分确认）**：假设 CEO 同意按第 5.1 节将 Phase 1 拆分为 `GD-2026-0001`（核心底座+双引擎浅层人脸+SQLite/CLI）-> `GD-2026-0002`（FastAPI 后端）-> `GD-2026-0003`（React/Vite 展示台）依次推进。验证与切换步骤：若 CEO 批准本 `Plan-v01.md`，在本单验收后由 Secretary 登记 `GD-2026-0002` 与 `GD-2026-0003`；若 CEO 希望合并任务单，可在审批前指示 Planner 升版 `Plan-v02.md`。
- **非阻塞假设 2（`RoleModelPolicy.md` 基线处理）**：当前保持 `Base Commit = bb13acf407ee40428f1ccbd3c9db70273f0be1b5` 免重跑 `stage`，通过 `CREATE AgentContext/RoleModelPolicy.md` + `AC-01` SHA-256 强校验保护该文件不被改动；Watchdog 在 `Acceptance.md` 的 `Unplanned Change Review` 中将其标为 `JUSTIFIED`（CEO 预置未跟踪策略文件，哈希未变）即可无缝通过 `--for watchdog` 与 `--for archive`。
- **非阻塞假设 3（本机访问 Figshare 拉取 Olivetti）**：假设本机网络可直接拉取 `fetch_olivetti_faces`（~1.5MB）；验证步骤：Worker 在 Step 7 实测 `uv run dnn compare --dataset-source olivetti`，若遇防火墙阻断则如实在 `ExecutionReport-A01.md` 记录原始错误并使用 CEO 放入 `data/raw/` 的标准人脸包或离线目录完成校验。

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
