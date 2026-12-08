# AI ENGINEERING TASK SPECIFICATION — GD-2026-0003 (Plan-v01)

## 0. Metadata
- Task ID: GD-2026-0003
- Plan Version: v01
- Status: APPROVED
- Workflow Version: v4.0
- Project Profile: core@4.0.0 + generic@4.0.0
- Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
- Task Level: L2
- Risk Level: R1
- Project / Engine / Platform: Deep-Neural-Network / Node.js v24.15.0 (npm 11.12.1) + React 19 + TypeScript 5.7 + Vite 6 / Windows 11 x86_64
- Branch / Base Commit: main / 2e0f1799711b4c17d6c27500d31548684c797a70
- Planner: Gemini 4 Carbon + Agent 模式 + high 档位
- Worker: Gemini 4 Hydrogen + Agent 模式 + high 档位
- Watchdog: 独立 Antigravity 会话 + Gemini 4 Hydrogen + medium 档位
- Context: 00-ContextManifest.md (commit 2e0f1799711b4c17d6c27500d31548684c797a70)
- Computer-Use Authorization: NONE
- Execution Attempt Cap: A01-A03
- Created At: 2026-12-08 13:18 (UTC+8)

## 1. Objective
作为项目 **Phase 1 全栈计划的收官第 3 棒（Phase 1C：React + TypeScript + Vite 工业级作品集展示与实时推理前端）**，在零改动已验收 Python 后端（commit `2e0f1799711b4c17d6c27500d31548684c797a70`）的前提下，依据本计划 **第 5.4 节锁定的前端核心架构、设计系统与可视化组件基准代码** 在 `frontend/` 目录完成工程落地、离线测试与全栈联调，并完善项目 `README.md`（托管块外）：

1. **精简前端工程与双主题科研设计系统装配（Protected Change）**：在 `frontend/` 构建基于 `React 19 + TypeScript 5.7 (strict) + Vite 6 + Vitest` 的独立前端工程；采用零编译插件风险的语义化 CSS Custom Properties 双主题设计系统（**默认深色科研实验室风 Dark Lab + 右上角一键切换浅色学术论文风 Light Academic**，兼顾作品集展示与课程实验报告白底截图需求）。
2. **100% 镜像后端 OpenAPI 的强类型客户端（`/api/v1/*`）**：落地与 `src/deep_neural_network/interfaces/api/schemas.py` 26 个 Pydantic DTO 一一对齐的 TypeScript 接口、`ApiClient` 与 `ApiClientError`（完整解析后端 `{ error: { code, message, details } }` 错误信封，支持 Vite `/api` 开发代理及 `VITE_API_BASE_URL` 环境变量覆盖）。
3. **四大核心工作区与定制原生 `<svg>` 科研可视化**：
   - **双引擎同基准对照看板（`ComparisonDashboardView`）**：对接 `/api/v1/comparisons` 与 `/comparisons/latest`，同屏展示作业 1 抽样协议（10–15 人样本库 / 5–10 人测试集 / Seed / PCA 维度）、`NumPy 纯手写版` vs `PyTorch 工程版` 准确率差值、Macro-F1 差值与训练速度比（`ComparisonDeltaDto`）、支持悬浮十字准星读数的 **原生 SVG 双引擎 Epoch 收敛曲线（`ConvergenceChart`）**、以及支持单元格探针与 Probe 测试人物高亮角标的 **原生 $K \times K$ 混淆矩阵热力图（`ConfusionMatrixHeatmap`）**；空库状态下自动呈现可一键复制的 `uv run dnn compare` 引导卡片。
   - **实时人脸推理实验室（`InferencePlaygroundView`）**：对接 `/api/v1/samples`、`/samples/{id}/image` 与 `POST /api/v1/infer`；同时支持 **一键点击内置标准测试人脸** 与 **本地拖拽/选择图片上传**（含 5 MB 前端预检），支持 **“双引擎同图并发对比推理”** 与“指定单次运行推理”两种模式，实时渲染原始图 vs `64×64` 灰度归一化张量预览（支持像素锐化切换）、Top-K 置信度分布条、毫秒级延迟及内置样本 Ground-Truth 命中校验标签。
   - **实验历史台账与深度详情（`RunsExplorerView`）**：对接 `/api/v1/runs`（按任务/引擎/数据源过滤与分页）及 `/api/v1/runs/{run_id}`，检视完整超参、产物 `SHA-256` 指纹、逐人 Precision/Recall/F1 明细表及一键复制 CLI 复现命令。
   - **总览与双阶段架构蓝图（`OverviewTasksView`）**：对接 `/api/v1/health` 与 `/api/v1/tasks`，展示系统在线脉冲、`assgts_1_shallow_face`（`ACTIVE`）与 `assgts_2_deep_vision`（Phase 2 `PLANNED` 扩展槽）卡片，以及四层单向架构与手写反向传播/SVD-PCA 核心数学摘要。
4. **严格类型/测试/构建门禁与对外 `README.md` 收官**：通过 `tsc --noEmit`、`vitest run`、`vite build` 与前后端真实进程联调验证，将前端门禁命令登记至 `AgentContext/BuildAndTest.md`，并在 `README.md` 托管块下方补齐专业作品集文档。

## 2. Non-goals
- **严禁触碰任何 Python 后端代码、测试或依赖配置**：`src/**`、`tests/**`、`pyproject.toml`、`uv.lock`、`.python-version`、`.gitignore` 全部列入 `Forbidden`，保持后端 `34 passed` 零改动。
- **不引入重型第三方 UI 组件库或图表库**：不安装 `echarts`、`recharts`、`chart.js`、`antd`、`mui`、`tailwindcss` 二进制插件或 `axios`，彻底杜绝 React 19 peer-dependency 冲突与巨型包体积膨胀。
- **不实现前端在线触发模型训练、样本标注上传、账号鉴权或 WebSocket 流**。
- **不实装 Phase 2（作业 2 深层图像识别）业务推理界面**：仅通过 `/api/v1/tasks` 动态渲染 `assgts_2_deep_vision`（`PLANNED`）扩展槽卡片与路线图说明。
- **不破坏 `README.md` 托管块与长期上下文档案，未经 CEO 明确授权不执行 `git commit / merge / push / tag / reset`**。

## 3. Current State
- **VERIFIED**（Git 基线与工作流状态）：仓库位于 `main` 分支，HEAD 为 `2e0f1799711b4c17d6c27500d31548684c797a70`（Phase 1B 验收提交）；`00-ContextManifest.md` 锁定同一 Base Commit 与 Profile Hash `sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86`；`python scripts/workflow-cli.py doctor .` 退出码为 0。
- **VERIFIED**（暂存上下文原路径映射）：`FeedDrop/` 含 Phase 1B 归档后的最新 8 份基线文件：`L1-ProjectOverview.md` -> `AgentContext/ProjectOverview.md`、`L1-CodingStandards.md` -> `AgentContext/CodingStandards.md`、`L1-BuildAndTest.md` -> `AgentContext/BuildAndTest.md`、`L2-ProjectBoard.md` -> `AgentContext/ProjectBoard.md`、`L2-Architecture.md` -> `AgentContext/Architecture.md`、`L2-ModuleMap.md` -> `AgentContext/ModuleMap.md`、`L2-Dependencies.md` -> `AgentContext/Dependencies.md`、`L3-git-recent-context.txt` -> `git:recent`。
- **VERIFIED**（Node 工具链与 `.gitignore` 覆盖实测）：本机已装 `Node.js v24.15.0` 与 `npm 11.12.1`；运行 `git check-ignore -v frontend/node_modules/pkg/index.js frontend/dist/index.html` 实测确认 `.gitignore` 第 27 行 `dist/` 与第 30 行 `node_modules/` 已自动递归忽略 `frontend/dist/` 与 `frontend/node_modules/`，本单无需修改 `.gitignore`。
- **VERIFIED**（后端 `/api/v1/*` 契约与 CORS 事实）：
  - `src/deep_neural_network/interfaces/api/routes.py` 与 `schemas.py` 已稳定暴露 10 条强类型接口：`GET /api/v1/health`、`GET /api/v1/tasks`、`GET /api/v1/runs`、`GET /api/v1/runs/{run_id}`、`GET /api/v1/comparisons`、`GET /api/v1/comparisons/latest`、`GET /api/v1/comparisons/{comparison_group_id}`、`GET /api/v1/samples`、`GET /api/v1/samples/{sample_id}/image`（返回 `image/png`）、`POST /api/v1/infer`（`multipart/form-data` 字段为 `file`、`run_id`、`engine`、`top_k`）。
  - `settings.py` 已默认放行 `http://localhost:5173`、`http://127.0.0.1:5173`、`http://localhost:4173`、`http://127.0.0.1:4173`、`http://localhost:3000`、`http://127.0.0.1:3000` CORS 白名单，单图上传上限为 `5,242,880` 字节（5 MB）。
  - `errors.py` 已将所有异常统一封装为 `{ "error": { "code": string, "message": string, "details": array | null } }`。
- **VERIFIED**（`README.md` 托管块现状）：`README.md` 第 1–13 行由 `<!-- BEGIN AGENT_WORKFLOW_KIT:generic:generic -->` 与 `<!-- END AGENT_WORKFLOW_KIT:generic:generic -->` 包裹，托管块外尚无项目介绍文档。

## 4. Constraints
- **前端依赖白名单硬约束（Protected Change）**：
  - `frontend/package.json` 的 `dependencies` 严格锁定为 **3 个包**：`react`（`^19.0.0`）、`react-dom`（`^19.0.0`）、`lucide-react`（`^0.475.0`）。
  - `devDependencies` 严格锁定为 **7 个包**：`typescript`（`~5.7.0`）、`vite`（`^6.1.0`）、`@vitejs/plugin-react`（`^4.3.4`）、`vitest`（`^3.0.0`）、`jsdom`（`^26.0.0`）、`@types/react`（`^19.0.0`）、`@types/react-dom`（`^19.0.0`）。
  - 严禁未经重审额外安装图表库、CSS 预处理器、状态管理库或 `@testing-library/*`（测试直接使用 React 19 原生 `act` + `createRoot` + `jsdom`，彻底规避 React 19 peerDependencies 冲突）。
- **TypeScript 严格无残留硬约束**：
  - `frontend/tsconfig.json` 必须启用 `"strict": true`、`"noUnusedLocals": true`、`"noUnusedParameters": true`、`"noFallthroughCasesInSwitch": true`、`"noEmit": true`，且**禁止启用 `incremental` 或 `composite`**，确保 `tsc --noEmit` 不会在仓库生成未忽略的 `*.tsbuildinfo` 脏文件。
- **托管块与前后端隔离硬约束**：
  - `README.md` 第 1–13 行 `AGENT_WORKFLOW_KIT` 托管块内部字节严禁任何改动，新增文档只能追加在 `<!-- END AGENT_WORKFLOW_KIT:generic:generic -->` 之后。
  - 严禁修改任何 Python 源码或后端配置；前端所有静态资源、测试与配置必须收敛在 `frontend/` 目录内。

## 5. Proposed Design

### 5.1 前端关键技术选型决策表（Software Architect 评审）

#### 选型 A：样式架构与视觉主题体系
| 维度 | 推荐：定制 CSS Custom Properties 双主题设计系统（`src/styles/index.css`） | 备选 A：Tailwind CSS v4（`@tailwindcss/vite` 原生二进制插件） | 备选 B：引入 Ant Design / MUI 组件库 |
| --- | --- | --- | --- |
| 方案 | 使用现代原生 CSS 变量、Grid/Flex、等宽数字 `tabular-nums` 构建语义化科研面板样式，内置 `[data-theme="dark"]`（深色科研实验室默认）与 `[data-theme="light"]`（浅色学术报告打印/截图态）一键切换 | 引入 `tailwindcss` 与 `@tailwindcss/vite` Rust 编译扩展 | 引入大型企业后台组件库 |
| 收益 | 零原生二进制编译依赖、CSS 产物 `< 10KB`、双主题切换瞬时完成、视觉克制统一，Worker 不会写出破碎的工具类拼写错误 | 原子类编写快 | 现成表格组件多 |
| 成本 | Planner 在 5.4.2 节统一设计 ~240 行高质感设计令牌与布局样式 | Windows 下需拉取 `@tailwindcss/oxide-win32-x64-msvc` 且 v3/v4 配置差异易出错 | 打包体积 > 500KB，后台模板感重，丧失作品集辨识度 |
| 淘汰理由 | **推荐采用**：兼顾工业作品集深色质感与课堂报告浅色截图实用性，构建稳定性 100% | **淘汰**：无需为 4 个工作区引入额外原生编译插件风险 | **淘汰**：重度依赖膨胀且视觉同质化 |

#### 选型 B：科研曲线与混淆矩阵可视化方案
| 维度 | 推荐：Planner 锁定的纯原生 React `<svg>` 交互式科研图表组件 | 备选 A：Recharts (`recharts`) | 备选 B：Apache ECharts (`echarts`) |
| --- | --- | --- | --- |
| 方案 | 编写类型安全的 `ConvergenceChart.tsx`（双引擎四曲线叠加 + 悬浮十字准星读数）与 `ConfusionMatrixHeatmap.tsx`（色阶矩阵 + Probe 人物徽章 + 单元格误判探针） | 引入 `recharts` + `react-is` | 引入 `echarts` Canvas 渲染器 |
| 收益 | 零外部图表依赖、零 React 19 peer 冲突、矢量缩放高清无锯齿、完全贴合神经网络 Epoch 与 $K \times K$ 矩阵领域语义 | 常规折线图配置简单 | 图表种类多 |
| 成本 | 约 220 行纯声明式 TSX 几何映射代码（已在 5.4.5–5.4.6 节完整给出） | React 19 下常报 `react-is` peer 冲突，不支持原生混淆矩阵热力图 | 压缩后仍增加 ~350KB+ 体积，JSDOM 单元测试需额外 mock Canvas |
| 淘汰理由 | **推荐采用**：包体积极致精简，JSDOM 单元测试可直接断言 SVG 节点与文本 | **淘汰**：peer 依赖摩擦且仍需手写混淆矩阵 | **淘汰**：体积过重且不利于无头 DOM 测试 |

### 5.2 信息架构与视觉语言规范
- **色彩与双引擎语义编码**：
  - **NumPy 纯手写引擎（`numpy_mlp`）**：主色采用 **科研青（Cyan `#06b6d4` / 浅色态 `#0284c7`）**，象征透明底层数学推导。
  - **PyTorch 工程引擎（`pytorch_mlp`）**：主色采用 **工程琥珀橙（Amber `#f59e0b` / 浅色态 `#d97706`）**，高对比度且对色觉友好（蓝青 vs 琥珀色盲安全配色！）。
  - **数值排版**：所有识别率、Loss、延迟、SHA-256 与矩阵计数一律启用等宽字体栈与 `font-variant-numeric: tabular-nums`，杜绝动态交互时数字抖动。
- **单页四工作区导航（`App.tsx`）**：
  1. `comparison` — **双引擎对照看板**（默认首屏）：对比组选择器、协议摘要、Delta PK 指标卡、Epoch 收敛对比图、双引擎混淆矩阵对比。
  2. `playground` — **实时推理实验室**：内置标准人脸快捷测 + 本地图片拖拽上传、**双引擎同图并发对比推理** / 指定 `run_id` 推理、`64×64` 灰度张量像素预览、Top-K 置信度条、统一错误信封提示。
  3. `runs` — **实验历史台账**：多维筛选（任务/引擎/数据源）+ 分页列表 + 右侧/下方单次运行深度检视面板（完整超参、逐人指标表、SHA-256、一键复制 `uv run dnn ...` 复现命令）。
  4. `overview` — **总览与扩展架构**：实时健康状态、Assignment 1（`ACTIVE`）与 Assignment 2（Phase 2 `PLANNED` 扩展槽）任务卡片、四层单向架构与手写反向传播/SVD-PCA 公式卡片。

### 5.3 目标目录结构（`frontend/`）
```text
frontend/
  package.json                          # [5.4.1 Planner 锁定]
  tsconfig.json                         # [5.4.1 Planner 锁定]
  vite.config.ts                        # [5.4.1 Planner 锁定]
  index.html                            # [5.5 Worker 补齐]
  src/
    vite-env.d.ts                       # [5.5 Worker 补齐]
    main.tsx                            # [5.5 Worker 补齐]
    styles/
      index.css                         # [5.4.2 Planner 锁定] 双主题科研实验室样式系统
    types/
      api.ts                            # [5.4.3 Planner 锁定] 26 个后端 DTO 精确镜像类型
    api/
      client.ts                         # [5.4.4 Planner 锁定] ApiClient + ApiClientError
    components/
      ConvergenceChart.tsx              # [5.4.5 Planner 锁定] 原生 SVG 双引擎收敛曲线
      ConfusionMatrixHeatmap.tsx        # [5.4.6 Planner 锁定] K×K 混淆矩阵热力图与逐人指标
      ComparisonDashboardView.tsx       # [5.4.7 Planner 锁定] 首屏双引擎对照主看板
      InferencePlaygroundView.tsx       # [5.4.8 Planner 锁定] 实时人脸推理实验室（支持双引擎同图对比）
      RunsExplorerView.tsx              # [5.5 Worker 实现] 实验台账过滤分页与运行详情检视器
      OverviewTasksView.tsx             # [5.5 Worker 实现] 系统健康、Phase 1/2 任务扩展槽与架构原理视图
    App.tsx                             # [5.4.9 Planner 锁定] 顶层应用导航外壳与双主题管理
    __tests__/
      api_client.test.ts                # [5.5 Worker 实现] API 契约与错误信封解析测试
      app_views.test.tsx                # [5.5 Worker 实现] 四大视图与 SVG/交互组件离线测试
```

### 5.4 前端核心配置、类型契约与可视化基准代码（Planner 锁定核心实现）

#### 5.4.1 `frontend/package.json`、`tsconfig.json` 与 `vite.config.ts`
```json
{
  "name": "deep-neural-network-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite --host 127.0.0.1 --port 5173",
    "build": "tsc --noEmit && vite build",
    "preview": "vite preview --host 127.0.0.1 --port 4173",
    "typecheck": "tsc --noEmit",
    "test": "vitest run"
  },
  "dependencies": {
    "lucide-react": "^0.475.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  },
  "devDependencies": {
    "@types/react": "^19.0.0",
    "@types/react-dom": "^19.0.0",
    "@vitejs/plugin-react": "^4.3.4",
    "jsdom": "^26.0.0",
    "typescript": "~5.7.0",
    "vite": "^6.1.0",
    "vitest": "^3.0.0"
  }
}
```

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "useDefineForClassFields": true,
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"]
}
```

```ts
// frontend/vite.config.ts
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const backendTarget = process.env.DNN_BACKEND_URL ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/api": {
        target: backendTarget,
        changeOrigin: true,
      },
    },
  },
  preview: {
    host: "127.0.0.1",
    port: 4173,
    proxy: {
      "/api": {
        target: backendTarget,
        changeOrigin: true,
      },
    },
  },
  test: {
    environment: "jsdom",
    globals: true,
    include: ["src/__tests__/**/*.test.{ts,tsx}"],
  },
});
```

#### 5.4.2 `frontend/src/styles/index.css`（双主题科研实验室设计系统）
```css
:root,
[data-theme="dark"] {
  --bg-canvas: #0b101b;
  --bg-surface: #121a2a;
  --bg-elevated: #182338;
  --bg-subtle: #0e1524;
  --border-subtle: rgba(148, 163, 184, 0.16);
  --border-strong: rgba(148, 163, 184, 0.32);
  --text-primary: #f1f5f9;
  --text-secondary: #94a3b8;
  --text-muted: #64748b;
  --accent-numpy: #22d3ee;
  --accent-numpy-soft: rgba(34, 211, 238, 0.14);
  --accent-pytorch: #fbbf24;
  --accent-pytorch-soft: rgba(251, 191, 36, 0.14);
  --status-ok: #34d399;
  --status-ok-soft: rgba(52, 211, 153, 0.14);
  --status-warn: #fbbf24;
  --status-err: #fb7185;
  --status-err-soft: rgba(251, 113, 133, 0.14);
  --chart-grid: rgba(148, 163, 184, 0.14);
  --shadow-card: 0 10px 28px -10px rgba(0, 0, 0, 0.55);
}

[data-theme="light"] {
  --bg-canvas: #f8fafc;
  --bg-surface: #ffffff;
  --bg-elevated: #f1f5f9;
  --bg-subtle: #f1f5f9;
  --border-subtle: #e2e8f0;
  --border-strong: #cbd5e1;
  --text-primary: #0f172a;
  --text-secondary: #475569;
  --text-muted: #64748b;
  --accent-numpy: #0284c7;
  --accent-numpy-soft: rgba(2, 132, 199, 0.1);
  --accent-pytorch: #d97706;
  --accent-pytorch-soft: rgba(217, 119, 6, 0.1);
  --status-ok: #059669;
  --status-ok-soft: rgba(5, 150, 105, 0.1);
  --status-warn: #d97706;
  --status-err: #e11d48;
  --status-err-soft: rgba(225, 29, 72, 0.08);
  --chart-grid: rgba(100, 116, 139, 0.18);
  --shadow-card: 0 4px 16px -4px rgba(15, 23, 42, 0.07);
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  background-color: var(--bg-canvas);
  color: var(--text-primary);
  font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
    "Microsoft YaHei", sans-serif;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}

code,
pre,
.mono {
  font-family: "JetBrains Mono", "Cascadia Code", Consolas, monospace;
  font-variant-numeric: tabular-nums;
}

.tabular {
  font-variant-numeric: tabular-nums;
}

.app-shell {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  background: var(--bg-surface);
  border-bottom: 1px solid var(--border-subtle);
  padding: 0.85rem 1.5rem;
}

.topbar-inner {
  max-width: 1380px;
  margin: 0 auto;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.brand-group {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, var(--accent-numpy-soft), var(--accent-pytorch-soft));
  border: 1px solid var(--border-strong);
  color: var(--accent-numpy);
}

.brand-title {
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: -0.01em;
  margin: 0;
}

.brand-subtitle {
  font-size: 0.75rem;
  color: var(--text-secondary);
  margin: 0;
}

.nav-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  background: var(--bg-subtle);
  padding: 0.28rem;
  border-radius: 10px;
  border: 1px solid var(--border-subtle);
}

.nav-tab {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.45rem 0.85rem;
  border-radius: 7px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s ease;
}

.nav-tab:hover {
  color: var(--text-primary);
}

.nav-tab.active {
  background: var(--bg-elevated);
  color: var(--text-primary);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}

.toolbar-actions {
  display: flex;
  align-items: center;
  gap: 0.55rem;
}

.main-container {
  max-width: 1380px;
  width: 100%;
  margin: 0 auto;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  padding: 1.25rem;
  box-shadow: var(--shadow-card);
}

.card-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.card-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.card-subtitle {
  margin: 0.2rem 0 0;
  font-size: 0.8rem;
  color: var(--text-secondary);
}

.grid-kpi {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1rem;
}

.grid-2col {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(420px, 1fr));
  gap: 1.25rem;
}

.kpi-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: 11px;
  padding: 1rem 1.15rem;
}

.kpi-label {
  font-size: 0.76rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-secondary);
  font-weight: 600;
}

.kpi-value {
  font-size: 1.65rem;
  font-weight: 700;
  margin-top: 0.3rem;
  font-variant-numeric: tabular-nums;
}

.kpi-meta {
  font-size: 0.78rem;
  color: var(--text-secondary);
  margin-top: 0.3rem;
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  padding: 0.18rem 0.55rem;
  border-radius: 999px;
  font-size: 0.73rem;
  font-weight: 600;
  border: 1px solid var(--border-subtle);
}

.badge-numpy {
  background: var(--accent-numpy-soft);
  color: var(--accent-numpy);
  border-color: var(--accent-numpy);
}

.badge-pytorch {
  background: var(--accent-pytorch-soft);
  color: var(--accent-pytorch);
  border-color: var(--accent-pytorch);
}

.badge-ok {
  background: var(--status-ok-soft);
  color: var(--status-ok);
}

.badge-planned {
  background: var(--bg-elevated);
  color: var(--text-secondary);
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  padding: 0.48rem 0.85rem;
  border-radius: 8px;
  border: 1px solid var(--border-strong);
  background: var(--bg-elevated);
  color: var(--text-primary);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s ease;
}

.btn:hover:not(:disabled) {
  border-color: var(--accent-numpy);
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-primary {
  background: var(--accent-numpy-soft);
  border-color: var(--accent-numpy);
  color: var(--accent-numpy);
}

.select-input,
.text-input {
  background: var(--bg-subtle);
  color: var(--text-primary);
  border: 1px solid var(--border-strong);
  border-radius: 8px;
  padding: 0.44rem 0.7rem;
  font-size: 0.82rem;
}

.alert-error {
  background: var(--status-err-soft);
  border: 1px solid var(--status-err);
  color: var(--status-err);
  padding: 0.85rem 1rem;
  border-radius: 10px;
  font-size: 0.84rem;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.82rem;
}

.data-table th,
.data-table td {
  padding: 0.6rem 0.75rem;
  text-align: left;
  border-bottom: 1px solid var(--border-subtle);
}

.data-table th {
  color: var(--text-secondary);
  font-weight: 600;
  font-size: 0.75rem;
  text-transform: uppercase;
}

.data-table tr:hover td {
  background: var(--bg-subtle);
}

.dropzone {
  border: 1.5px dashed var(--border-strong);
  border-radius: 11px;
  padding: 1.35rem;
  text-align: center;
  background: var(--bg-subtle);
  cursor: pointer;
  transition: border-color 0.15s ease;
}

.dropzone:hover,
.dropzone.dragging {
  border-color: var(--accent-numpy);
}

.sample-strip {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(76px, 1fr));
  gap: 0.6rem;
}

.sample-thumb-btn {
  background: var(--bg-subtle);
  border: 1px solid var(--border-subtle);
  border-radius: 8px;
  padding: 0.35rem;
  cursor: pointer;
  color: var(--text-secondary);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.7rem;
}

.sample-thumb-btn.selected,
.sample-thumb-btn:hover {
  border-color: var(--accent-numpy);
  color: var(--text-primary);
}

.pixel-face {
  image-rendering: pixelated;
  border-radius: 6px;
  border: 1px solid var(--border-strong);
}

.prob-bar-track {
  height: 8px;
  background: var(--bg-subtle);
  border-radius: 999px;
  overflow: hidden;
}

.prob-bar-fill {
  height: 100%;
  border-radius: 999px;
  transition: width 0.25s ease;
}

@media (max-width: 768px) {
  .grid-2col {
    grid-template-columns: 1fr;
  }
  .main-container {
    padding: 1rem;
  }
}
```

#### 5.4.3 `frontend/src/types/api.ts`（1:1 对齐后端 `schemas.py`）
```ts
/**
 * Strict TypeScript mirror of FastAPI Pydantic v2 DTOs (`interfaces/api/schemas.py`).
 */

export type TaskStatus = "ACTIVE" | "PLANNED";
export type EngineKind = "numpy_mlp" | "pytorch_mlp";

export interface ErrorDetailDto {
  code: string;
  message: string;
  details: Array<Record<string, unknown>> | null;
}

export interface ErrorResponseDto {
  error: ErrorDetailDto;
}

export interface HealthResponseDto {
  status: "ok";
  service: string;
  version: string;
  active_phase: number;
  database_connected: boolean;
  total_runs: number;
  total_comparison_groups: number;
  timestamp_utc: string;
}

export interface InputShapeDto {
  channels: number;
  height: number;
  width: number;
}

export interface TaskSpecDto {
  task_id: string;
  phase: number;
  title: string;
  status: TaskStatus;
  input_shape: InputShapeDto;
  supported_engines: string[];
  description: string;
  run_count: number;
}

export interface TaskListResponseDto {
  items: TaskSpecDto[];
}

export interface SamplingConfigDto {
  seed: number;
  gallery_size: number;
  probe_size: number;
  train_ratio: number;
}

export interface FeatureConfigDto {
  feature_mode: string;
  pca_components: number;
  whiten: boolean;
  eps: number;
  effective_output_dim: number;
}

export interface TrainingConfigDto {
  engine: string;
  hidden_dim: number;
  activation: string;
  optimizer: string;
  learning_rate: number;
  weight_decay: number;
  epochs: number;
  batch_size: number;
  seed: number;
  device: string;
}

export interface RunConfigDetailDto {
  sampling: SamplingConfigDto;
  feature: FeatureConfigDto;
  training: TrainingConfigDto;
}

export interface RunProtocolDto {
  class_subject_ids: string[];
  probe_class_indices: number[];
  selected_gallery_subjects: string[];
  selected_probe_subjects: string[];
  train_sample_count: number;
  probe_sample_count: number;
  gallery_test_sample_count: number;
}

export interface EpochMetricDto {
  epoch: number;
  train_loss: number;
  train_accuracy: number;
  eval_loss: number;
  eval_accuracy: number;
}

export interface SubjectMetricDto {
  class_index: number;
  subject_id: string;
  is_probe: boolean;
  precision: number;
  recall: number;
  f1: number;
  support: number;
}

export interface RunMetricsDetailDto {
  probe_accuracy: number;
  probe_top3_accuracy: number;
  full_gallery_accuracy: number;
  macro_f1: number;
  confusion_matrix: number[][];
  per_subject_metrics: SubjectMetricDto[];
  epoch_history: EpochMetricDto[];
}

export interface RunSummaryDto {
  run_id: string;
  task_id: string;
  comparison_group_id: string | null;
  engine: string;
  dataset_source: string;
  dataset_id: string;
  seed: number;
  status: string;
  device: string;
  primary_metric_name: string;
  primary_accuracy: number;
  full_gallery_accuracy: number | null;
  macro_f1: number;
  train_duration_ms: number;
  infer_latency_ms: number;
  parameter_count: number;
  gallery_size: number;
  probe_size: number;
  feature_mode: string;
  effective_feature_dim: number;
  hidden_dim: number;
  activation: string;
  optimizer: string;
  epochs: number;
  created_at: string;
}

export interface PaginatedRunListResponseDto {
  total: number;
  limit: number;
  offset: number;
  items: RunSummaryDto[];
}

export interface RunDetailDto extends RunSummaryDto {
  artifact_dir: string;
  artifact_sha256: string;
  config: RunConfigDetailDto;
  protocol: RunProtocolDto;
  metrics: RunMetricsDetailDto;
}

export interface ComparisonDeltaDto {
  numpy_run_id: string | null;
  pytorch_run_id: string | null;
  probe_accuracy_diff_pytorch_minus_numpy: number | null;
  macro_f1_diff_pytorch_minus_numpy: number | null;
  train_speedup_numpy_over_pytorch: number | null;
  higher_accuracy_engine: string | null;
  faster_train_engine: string | null;
}

export interface ComparisonSummaryDto {
  comparison_group_id: string;
  task_id: string;
  dataset_source: string;
  dataset_id: string;
  seed: number;
  created_at: string;
  engines: string[];
  numpy_probe_accuracy: number | null;
  pytorch_probe_accuracy: number | null;
  delta: ComparisonDeltaDto;
}

export interface ComparisonGroupListResponseDto {
  total: number;
  limit: number;
  offset: number;
  items: ComparisonSummaryDto[];
}

export interface ComparisonDetailDto {
  comparison_group_id: string;
  task_id: string;
  dataset_source: string;
  dataset_id: string;
  seed: number;
  created_at: string;
  config_summary: RunConfigDetailDto;
  protocol: RunProtocolDto;
  runs: RunDetailDto[];
  delta: ComparisonDeltaDto;
}

export interface SampleFaceItemDto {
  sample_id: string;
  source: string;
  subject_id: string;
  label: string;
  image_url: string;
  preview_png_base64: string;
}

export interface SampleFaceListResponseDto {
  items: SampleFaceItemDto[];
}

export interface PredictionItemDto {
  rank: number;
  class_index: number;
  subject_id: string;
  confidence: number;
}

export interface InferenceResponseDto {
  run_id: string;
  task_id: string;
  engine: string;
  dataset_source: string;
  predicted_class_index: number;
  predicted_subject_id: string;
  confidence: number;
  latency_ms: number;
  filename: string | null;
  top_k: PredictionItemDto[];
  preprocessed_preview_png_base64: string;
}
```

#### 5.4.4 `frontend/src/api/client.ts`（统一错误信封解析与超时防护客户端）
```ts
import type {
  ComparisonDetailDto,
  ComparisonGroupListResponseDto,
  EngineKind,
  ErrorDetailDto,
  HealthResponseDto,
  InferenceResponseDto,
  PaginatedRunListResponseDto,
  RunDetailDto,
  SampleFaceListResponseDto,
  TaskListResponseDto,
} from "../types/api";

export class ApiClientError extends Error {
  public readonly statusCode: number;
  public readonly code: string;
  public readonly details: Array<Record<string, unknown>> | null;

  constructor(
    statusCode: number,
    code: string,
    message: string,
    details: Array<Record<string, unknown>> | null = null,
  ) {
    super(message);
    this.name = "ApiClientError";
    this.statusCode = statusCode;
    this.code = code;
    this.details = details;
  }
}

export interface RunsFilterParams {
  task_id?: string;
  engine?: string;
  dataset_source?: string;
  comparison_group_id?: string;
  limit?: number;
  offset?: number;
}

export interface InferRequestParams {
  file: File | Blob;
  filename?: string;
  runId?: string;
  engine?: EngineKind;
  topK?: number;
}

function isErrorEnvelope(payload: unknown): payload is { error: ErrorDetailDto } {
  if (typeof payload !== "object" || payload === null || !("error" in payload)) {
    return false;
  }
  const inner = (payload as { error: unknown }).error;
  return (
    typeof inner === "object" &&
    inner !== null &&
    typeof (inner as ErrorDetailDto).code === "string" &&
    typeof (inner as ErrorDetailDto).message === "string"
  );
}

export class DnnApiClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;

  constructor(baseUrl?: string, timeoutMs = 15000) {
    const envBase =
      typeof import.meta !== "undefined" && import.meta.env?.VITE_API_BASE_URL
        ? String(import.meta.env.VITE_API_BASE_URL)
        : "";
    this.baseUrl = (baseUrl ?? envBase).replace(/\/+$/, "");
    this.timeoutMs = timeoutMs;
  }

  public async getHealth(): Promise<HealthResponseDto> {
    return this.requestJson<HealthResponseDto>("/api/v1/health");
  }

  public async listTasks(): Promise<TaskListResponseDto> {
    return this.requestJson<TaskListResponseDto>("/api/v1/tasks");
  }

  public async listRuns(params: RunsFilterParams = {}): Promise<PaginatedRunListResponseDto> {
    const qs = this.buildQuery({
      task_id: params.task_id,
      engine: params.engine,
      dataset_source: params.dataset_source,
      comparison_group_id: params.comparison_group_id,
      limit: params.limit,
      offset: params.offset,
    });
    return this.requestJson<PaginatedRunListResponseDto>(`/api/v1/runs${qs}`);
  }

  public async getRunDetail(runId: string): Promise<RunDetailDto> {
    return this.requestJson<RunDetailDto>(`/api/v1/runs/${encodeURIComponent(runId)}`);
  }

  public async listComparisons(
    params: { task_id?: string; dataset_source?: string; limit?: number; offset?: number } = {},
  ): Promise<ComparisonGroupListResponseDto> {
    const qs = this.buildQuery(params);
    return this.requestJson<ComparisonGroupListResponseDto>(`/api/v1/comparisons${qs}`);
  }

  public async getLatestComparison(
    params: { task_id?: string; dataset_source?: string } = {},
  ): Promise<ComparisonDetailDto> {
    const qs = this.buildQuery(params);
    return this.requestJson<ComparisonDetailDto>(`/api/v1/comparisons/latest${qs}`);
  }

  public async getComparisonDetail(groupId: string): Promise<ComparisonDetailDto> {
    return this.requestJson<ComparisonDetailDto>(
      `/api/v1/comparisons/${encodeURIComponent(groupId)}`,
    );
  }

  public async listSamples(limit = 12): Promise<SampleFaceListResponseDto> {
    return this.requestJson<SampleFaceListResponseDto>(`/api/v1/samples?limit=${limit}`);
  }

  public async fetchSampleBlob(sampleId: string): Promise<Blob> {
    const res = await this.rawFetch(
      `/api/v1/samples/${encodeURIComponent(sampleId)}/image`,
      { method: "GET" },
    );
    if (!res.ok) {
      await this.throwParsedError(res);
    }
    return res.blob();
  }

  public async inferFace(params: InferRequestParams): Promise<InferenceResponseDto> {
    const form = new FormData();
    const fname =
      params.filename ?? (params.file instanceof File ? params.file.name : "sample.png");
    form.append("file", params.file, fname);
    if (params.runId) {
      form.append("run_id", params.runId);
    }
    if (params.engine) {
      form.append("engine", params.engine);
    }
    form.append("top_k", String(params.topK ?? 5));

    return this.requestJson<InferenceResponseDto>("/api/v1/infer", {
      method: "POST",
      body: form,
    });
  }

  private buildQuery(record: Record<string, string | number | undefined>): string {
    const sp = new URLSearchParams();
    for (const [key, val] of Object.entries(record)) {
      if (val !== undefined && val !== "") {
        sp.set(key, String(val));
      }
    }
    const str = sp.toString();
    return str ? `?${str}` : "";
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<T> {
    const res = await this.rawFetch(path, init);
    if (!res.ok) {
      await this.throwParsedError(res);
    }
    return (await res.json()) as T;
  }

  private async rawFetch(path: string, init?: RequestInit): Promise<Response> {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);
    try {
      return await fetch(`${this.baseUrl}${path}`, {
        ...init,
        signal: controller.signal,
      });
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        throw new ApiClientError(0, "REQUEST_TIMEOUT", "请求后端服务超时，请确认 dnn serve 已启动。");
      }
      throw new ApiClientError(
        0,
        "NETWORK_ERROR",
        err instanceof Error ? err.message : "无法连接后端 API 服务。",
      );
    } finally {
      clearTimeout(timer);
    }
  }

  private async throwParsedError(res: Response): Promise<never> {
    let payload: unknown = null;
    try {
      payload = await res.json();
    } catch {
      payload = null;
    }
    if (isErrorEnvelope(payload)) {
      throw new ApiClientError(
        res.status,
        payload.error.code,
        payload.error.message,
        payload.error.details,
      );
    }
    throw new ApiClientError(
      res.status,
      `HTTP_${res.status}`,
      `HTTP 请求失败（状态码 ${res.status}）`,
    );
  }
}

export const defaultApiClient = new DnnApiClient();
```

#### 5.4.5 `frontend/src/components/ConvergenceChart.tsx`（原生 SVG 双引擎收敛对比曲线）
```tsx
import { useState } from "react";
import type { EpochMetricDto } from "../types/api";

export interface ConvergenceSeries {
  engine: string;
  label: string;
  colorVar: string;
  history: EpochMetricDto[];
}

interface ConvergenceChartProps {
  seriesList: ConvergenceSeries[];
}

type ChartMetricMode = "accuracy" | "loss";

export function ConvergenceChart({ seriesList }: ConvergenceChartProps) {
  const [mode, setMode] = useState<ChartMetricMode>("accuracy");
  const [hoverEpoch, setHoverEpoch] = useState<number | null>(null);

  const nonEmpty = seriesList.filter((s) => s.history.length > 0);
  if (nonEmpty.length === 0) {
    return <p className="card-subtitle">暂无 Epoch 收敛轨迹记录。</p>;
  }

  const width = 680;
  const height = 280;
  const padLeft = 52;
  const padRight = 20;
  const padTop = 18;
  const padBottom = 34;
  const plotW = width - padLeft - padRight;
  const plotH = height - padTop - padBottom;

  const maxEpoch = Math.max(
    1,
    ...nonEmpty.flatMap((s) => s.history.map((pt) => pt.epoch)),
  );

  const allValues = nonEmpty.flatMap((s) =>
    s.history.flatMap((pt) =>
      mode === "accuracy"
        ? [pt.train_accuracy, pt.eval_accuracy]
        : [pt.train_loss, pt.eval_loss],
    ),
  );
  const yMin = mode === "accuracy" ? 0 : 0;
  const rawMax = Math.max(...allValues, mode === "accuracy" ? 1 : 0.1);
  const yMax = mode === "accuracy" ? 1.0 : rawMax * 1.08;

  const toX = (epoch: number) =>
    padLeft + ((epoch - 1) / Math.max(1, maxEpoch - 1)) * plotW;
  const toY = (val: number) =>
    padTop + plotH - ((val - yMin) / Math.max(1e-9, yMax - yMin)) * plotH;

  const buildPath = (pts: Array<{ x: number; y: number }>): string =>
    pts
      .map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`)
      .join(" ");

  const activeEpoch = hoverEpoch ?? maxEpoch;

  return (
    <div>
      <div className="card-header" style={{ marginBottom: "0.65rem" }}>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", fontSize: "0.78rem" }}>
          {nonEmpty.map((s) => {
            const pt =
              s.history.find((h) => h.epoch === activeEpoch) ??
              s.history[s.history.length - 1];
            const evalVal =
              mode === "accuracy"
                ? `${(pt.eval_accuracy * 100).toFixed(1)}%`
                : pt.eval_loss.toFixed(4);
            const trainVal =
              mode === "accuracy"
                ? `${(pt.train_accuracy * 100).toFixed(1)}%`
                : pt.train_loss.toFixed(4);
            return (
              <span key={s.engine} className="badge tabular" style={{ borderColor: s.colorVar }}>
                <strong style={{ color: s.colorVar }}>{s.label}</strong>
                <span>Epoch {pt.epoch}:</span>
                <span>Probe={evalVal}</span>
                <span style={{ color: "var(--text-muted)" }}>(Train={trainVal})</span>
              </span>
            );
          })}
        </div>
        <div style={{ display: "flex", gap: "0.35rem" }}>
          <button
            type="button"
            className={`btn ${mode === "accuracy" ? "btn-primary" : ""}`}
            onClick={() => setMode("accuracy")}
          >
            识别率曲线 Accuracy
          </button>
          <button
            type="button"
            className={`btn ${mode === "loss" ? "btn-primary" : ""}`}
            onClick={() => setMode("loss")}
          >
            损失曲线 Loss
          </button>
        </div>
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        style={{ width: "100%", height: "auto", display: "block" }}
        role="img"
        aria-label={`Epoch ${mode} convergence chart`}
        onMouseMove={(e) => {
          const rect = e.currentTarget.getBoundingClientRect();
          const relX = ((e.clientX - rect.left) / rect.width) * width - padLeft;
          const ratio = Math.min(1, Math.max(0, relX / plotW));
          setHoverEpoch(Math.max(1, Math.round(1 + ratio * (maxEpoch - 1))));
        }}
        onMouseLeave={() => setHoverEpoch(null)}
      >
        {[0, 0.25, 0.5, 0.75, 1].map((tick) => {
          const val = yMin + tick * (yMax - yMin);
          const y = toY(val);
          const label =
            mode === "accuracy" ? `${Math.round(val * 100)}%` : val.toFixed(2);
          return (
            <g key={tick}>
              <line
                x1={padLeft}
                y1={y}
                x2={width - padRight}
                y2={y}
                stroke="var(--chart-grid)"
                strokeDasharray="3 3"
              />
              <text
                x={padLeft - 8}
                y={y + 4}
                textAnchor="end"
                fontSize="11"
                fill="var(--text-secondary)"
              >
                {label}
              </text>
            </g>
          );
        })}

        {nonEmpty.map((s) => {
          const evalPts = s.history.map((pt) => ({
            x: toX(pt.epoch),
            y: toY(mode === "accuracy" ? pt.eval_accuracy : pt.eval_loss),
          }));
          const trainPts = s.history.map((pt) => ({
            x: toX(pt.epoch),
            y: toY(mode === "accuracy" ? pt.train_accuracy : pt.train_loss),
          }));
          return (
            <g key={s.engine}>
              <path
                d={buildPath(trainPts)}
                fill="none"
                stroke={s.colorVar}
                strokeWidth="1.4"
                strokeDasharray="4 4"
                opacity="0.55"
              />
              <path
                d={buildPath(evalPts)}
                fill="none"
                stroke={s.colorVar}
                strokeWidth="2.4"
              />
            </g>
          );
        })}

        {hoverEpoch !== null && (
          <line
            x1={toX(hoverEpoch)}
            y1={padTop}
            x2={toX(hoverEpoch)}
            y2={padTop + plotH}
            stroke="var(--text-secondary)"
            strokeWidth="1"
            strokeDasharray="2 2"
          />
        )}

        <text
          x={padLeft + plotW / 2}
          y={height - 6}
          textAnchor="middle"
          fontSize="11"
          fill="var(--text-secondary)"
        >
          训练轮次 Epoch (1 – {maxEpoch}，实线: Probe 留出测试集 / 虚线: 训练集)
        </text>
      </svg>
    </div>
  );
}
```

#### 5.4.6 `frontend/src/components/ConfusionMatrixHeatmap.tsx`（$K \times K$ 混淆矩阵热力图）
```tsx
import { useState } from "react";
import type { SubjectMetricDto } from "../types/api";

interface ConfusionMatrixHeatmapProps {
  title: string;
  accentVar: string;
  matrix: number[][];
  classSubjectIds: string[];
  probeClassIndices: number[];
  perSubjectMetrics: SubjectMetricDto[];
}

export function ConfusionMatrixHeatmap({
  title,
  accentVar,
  matrix,
  classSubjectIds,
  probeClassIndices,
  perSubjectMetrics,
}: ConfusionMatrixHeatmapProps) {
  const [selectedCell, setSelectedCell] = useState<{ row: number; col: number } | null>(
    null,
  );
  const probeSet = new Set(probeClassIndices);
  const maxCount = Math.max(1, ...matrix.flat());

  return (
    <div className="card">
      <div className="card-header">
        <div>
          <h3 className="card-title">
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: "50%",
                background: accentVar,
                display: "inline-block",
              }}
            />
            {title}
          </h3>
          <p className="card-subtitle">
            行: 真实人物 (带 ★ 为随机抽中 Probe 测试人物) · 列: 样本库 K 类预测结果
          </p>
        </div>
      </div>

      <div style={{ overflowX: "auto" }}>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: `84px repeat(${classSubjectIds.length}, minmax(28px, 1fr))`,
            gap: "3px",
            fontSize: "0.72rem",
            alignItems: "center",
          }}
        >
          <div />
          {classSubjectIds.map((subj, colIdx) => (
            <div
              key={subj}
              className="mono"
              style={{
                textAlign: "center",
                color: probeSet.has(colIdx) ? "var(--text-primary)" : "var(--text-muted)",
                fontSize: "0.66rem",
                overflow: "hidden",
                textOverflow: "ellipsis",
              }}
              title={`预测类 #${colIdx}: ${subj}`}
            >
              {subj.replace("olivetti_", "s")}
            </div>
          ))}

          {matrix.map((rowVals, rowIdx) => {
            const subj = classSubjectIds[rowIdx] ?? `c${rowIdx}`;
            const isProbe = probeSet.has(rowIdx);
            return (
              <div key={`row-${subj}`} style={{ display: "contents" }}>
                <div
                  className="mono"
                  style={{
                    fontSize: "0.7rem",
                    color: isProbe ? "var(--text-primary)" : "var(--text-muted)",
                    fontWeight: isProbe ? 700 : 400,
                    paddingRight: "4px",
                    whiteSpace: "nowrap",
                  }}
                  title={subj}
                >
                  {isProbe ? "★ " : "  "}
                  {subj.replace("olivetti_", "s")}
                </div>
                {rowVals.map((count, colIdx) => {
                  const isDiag = rowIdx === colIdx;
                  const intensity = count > 0 ? 0.18 + 0.72 * (count / maxCount) : 0;
                  const bg =
                    count === 0
                      ? "var(--bg-subtle)"
                      : isDiag
                        ? `rgba(52, 211, 153, ${intensity.toFixed(2)})`
                        : `rgba(251, 113, 133, ${intensity.toFixed(2)})`;
                  return (
                    <button
                      key={`cell-${rowIdx}-${colIdx}`}
                      type="button"
                      className="mono"
                      onClick={() => setSelectedCell({ row: rowIdx, col: colIdx })}
                      style={{
                        aspectRatio: "1 / 1",
                        border: "1px solid var(--border-subtle)",
                        borderRadius: "4px",
                        background: bg,
                        color: count > 0 ? "var(--text-primary)" : "var(--text-muted)",
                        fontSize: "0.72rem",
                        fontWeight: count > 0 ? 700 : 400,
                        cursor: "pointer",
                        padding: 0,
                      }}
                      title={`真实 ${subj} -> 预测 ${classSubjectIds[colIdx]}: ${count}`}
                    >
                      {count}
                    </button>
                  );
                })}
              </div>
            );
          })}
        </div>
      </div>

      {selectedCell !== null && (
        <div
          className="mono"
          style={{
            marginTop: "0.75rem",
            padding: "0.5rem 0.75rem",
            borderRadius: "7px",
            background: "var(--bg-subtle)",
            fontSize: "0.76rem",
          }}
        >
          单元格探针：真实人物{" "}
          <strong>{classSubjectIds[selectedCell.row]}</strong> → 预测为{" "}
          <strong>{classSubjectIds[selectedCell.col]}</strong>，样本数 ={" "}
          <strong>{matrix[selectedCell.row]?.[selectedCell.col] ?? 0}</strong>
          {selectedCell.row === selectedCell.col ? "（对角线正确识别）" : "（跨类混淆误判）"}
        </div>
      )}

      <details style={{ marginTop: "0.85rem", fontSize: "0.8rem" }}>
        <summary style={{ cursor: "pointer", color: "var(--text-secondary)", fontWeight: 600 }}>
          展开逐人 Precision / Recall / F1 明细（共 {perSubjectMetrics.length} 类）
        </summary>
        <table className="data-table tabular" style={{ marginTop: "0.5rem" }}>
          <thead>
            <tr>
              <th>人物 ID</th>
              <th>角色</th>
              <th>Support</th>
              <th>Precision</th>
              <th>Recall</th>
              <th>F1</th>
            </tr>
          </thead>
          <tbody>
            {perSubjectMetrics.map((m) => (
              <tr key={m.class_index}>
                <td className="mono">{m.subject_id}</td>
                <td>{m.is_probe ? "★ Probe 测试" : "Gallery 样本库"}</td>
                <td>{m.support}</td>
                <td>{(m.precision * 100).toFixed(1)}%</td>
                <td>{(m.recall * 100).toFixed(1)}%</td>
                <td>{(m.f1 * 100).toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  );
}
```

#### 5.4.7 `frontend/src/components/ComparisonDashboardView.tsx`（双引擎对照主看板）
```tsx
import { ArrowRightLeft, Copy, Terminal } from "lucide-react";
import { useState } from "react";
import type { ComparisonDetailDto, ComparisonSummaryDto } from "../types/api";
import { ConfusionMatrixHeatmap } from "./ConfusionMatrixHeatmap";
import { ConvergenceChart } from "./ConvergenceChart";

interface ComparisonDashboardViewProps {
  groups: ComparisonSummaryDto[];
  activeComparison: ComparisonDetailDto | null;
  loading: boolean;
  onSelectGroup: (groupId: string) => void;
  onRefresh: () => void;
}

const CLI_COMPARE_CMD =
  "uv run dnn compare --dataset-source olivetti --seed 42 --gallery-size 12 --probe-size 8";

export function ComparisonDashboardView({
  groups,
  activeComparison,
  loading,
  onSelectGroup,
  onRefresh,
}: ComparisonDashboardViewProps) {
  const [copied, setCopied] = useState(false);

  if (!loading && !activeComparison) {
    return (
      <div className="card" style={{ textAlign: "center", padding: "2.5rem 1.5rem" }}>
        <Terminal size={36} style={{ color: "var(--accent-numpy)", marginBottom: "0.5rem" }} />
        <h2 style={{ margin: "0 0 0.5rem", fontSize: "1.15rem" }}>
          尚未检测到双引擎配对对比实验记录
        </h2>
        <p className="card-subtitle" style={{ maxWidth: 560, margin: "0 auto 1.2rem" }}>
          请先在项目根目录执行以下 CLI 命令，在同一随机种子、同一 10–15 人样本库与 5–10
          人测试集下运行手写 NumPy 与 PyTorch 配对实验并写入 SQLite：
        </p>
        <pre
          className="mono"
          style={{
            background: "var(--bg-subtle)",
            padding: "0.8rem 1rem",
            borderRadius: "8px",
            display: "inline-block",
            border: "1px solid var(--border-strong)",
            fontSize: "0.82rem",
          }}
        >
          {CLI_COMPARE_CMD}
        </pre>
        <div style={{ marginTop: "1rem", display: "flex", justifyContent: "center", gap: "0.6rem" }}>
          <button
            type="button"
            className="btn"
            onClick={() => {
              void navigator.clipboard?.writeText(CLI_COMPARE_CMD);
              setCopied(true);
              setTimeout(() => setCopied(false), 1800);
            }}
          >
            <Copy size={14} />
            {copied ? "已复制命令" : "复制训练命令"}
          </button>
          <button type="button" className="btn btn-primary" onClick={onRefresh}>
            我已完成训练，刷新看板
          </button>
        </div>
      </div>
    );
  }

  if (!activeComparison) {
    return <div className="card">正在加载双引擎对比实验数据...</div>;
  }

  const npRun = activeComparison.runs.find((r) => r.engine === "numpy_mlp");
  const ptRun = activeComparison.runs.find((r) => r.engine === "pytorch_mlp");
  const delta = activeComparison.delta;
  const cfg = activeComparison.config_summary;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
      <div className="card">
        <div className="card-header" style={{ marginBottom: "0.75rem" }}>
          <div>
            <h2 className="card-title">
              <ArrowRightLeft size={18} style={{ color: "var(--accent-numpy)" }} />
              NumPy 纯手写浅层网络 vs PyTorch 工程版同基准对照
            </h2>
            <p className="card-subtitle">
              协议：数据源 <strong>{activeComparison.dataset_source}</strong> (
              {activeComparison.dataset_id}) · 随机种子 <strong>Seed={activeComparison.seed}</strong>{" "}
              · 样本库 <strong>{cfg.sampling.gallery_size} 人</strong> (训练{" "}
              {activeComparison.protocol.train_sample_count} 张) · 随机抽样测试{" "}
              <strong>{cfg.sampling.probe_size} 人</strong> (留出测试{" "}
              {activeComparison.protocol.probe_sample_count} 张) · 特征{" "}
              <strong>
                {cfg.feature.feature_mode.toUpperCase()} ({cfg.feature.effective_output_dim} 维)
              </strong>
            </p>
          </div>
          {groups.length > 0 && (
            <label style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
              对比实验组：{" "}
              <select
                className="select-input mono"
                value={activeComparison.comparison_group_id}
                onChange={(e) => onSelectGroup(e.target.value)}
              >
                {groups.map((g) => (
                  <option key={g.comparison_group_id} value={g.comparison_group_id}>
                    {g.comparison_group_id} ({g.dataset_source}, seed={g.seed})
                  </option>
                ))}
              </select>
            </label>
          )}
        </div>

        <div className="grid-kpi">
          <div className="kpi-card">
            <div className="kpi-label">NumPy 手写版识别率 (Probe)</div>
            <div className="kpi-value" style={{ color: "var(--accent-numpy)" }}>
              {npRun ? `${(npRun.primary_accuracy * 100).toFixed(2)}%` : "N/A"}
            </div>
            <div className="kpi-meta tabular">
              Top-3: {npRun ? `${(npRun.metrics.probe_top3_accuracy * 100).toFixed(1)}%` : "-"} ·
              Macro-F1: {npRun ? npRun.macro_f1.toFixed(4) : "-"}
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">PyTorch 工程版识别率 (Probe)</div>
            <div className="kpi-value" style={{ color: "var(--accent-pytorch)" }}>
              {ptRun ? `${(ptRun.primary_accuracy * 100).toFixed(2)}%` : "N/A"}
            </div>
            <div className="kpi-meta tabular">
              Top-3: {ptRun ? `${(ptRun.metrics.probe_top3_accuracy * 100).toFixed(1)}%` : "-"} ·
              Macro-F1: {ptRun ? ptRun.macro_f1.toFixed(4) : "-"}
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">识别率差值 Δ (PyTorch - NumPy)</div>
            <div className="kpi-value">
              {delta.probe_accuracy_diff_pytorch_minus_numpy !== null
                ? `${delta.probe_accuracy_diff_pytorch_minus_numpy >= 0 ? "+" : ""}${(
                    delta.probe_accuracy_diff_pytorch_minus_numpy * 100
                  ).toFixed(2)} pp`
                : "N/A"}
            </div>
            <div className="kpi-meta">
              同构参数量：{npRun?.parameter_count ?? "-"} vs {ptRun?.parameter_count ?? "-"} (
              {cfg.training.activation.toUpperCase()}-{cfg.training.hidden_dim},{" "}
              {cfg.training.optimizer})
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">训练耗时与加速比</div>
            <div className="kpi-value">
              {delta.train_speedup_numpy_over_pytorch !== null
                ? `${delta.train_speedup_numpy_over_pytorch.toFixed(2)}x`
                : "N/A"}
            </div>
            <div className="kpi-meta tabular">
              NumPy: {npRun ? `${npRun.train_duration_ms.toFixed(1)} ms` : "-"} · PyTorch:{" "}
              {ptRun ? `${ptRun.train_duration_ms.toFixed(1)} ms (${ptRun.device})` : "-"}
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">双引擎训练收敛曲线对比（{cfg.training.epochs} Epochs）</h3>
            <p className="card-subtitle">
              移动鼠标可精确检视任一轮次双引擎在留出 Probe 测试集与训练集上的表现
            </p>
          </div>
        </div>
        <ConvergenceChart
          seriesList={[
            ...(npRun
              ? [
                  {
                    engine: "numpy_mlp",
                    label: "NumPy 手写 MLP",
                    colorVar: "var(--accent-numpy)",
                    history: npRun.metrics.epoch_history,
                  },
                ]
              : []),
            ...(ptRun
              ? [
                  {
                    engine: "pytorch_mlp",
                    label: "PyTorch 工程 MLP",
                    colorVar: "var(--accent-pytorch)",
                    history: ptRun.metrics.epoch_history,
                  },
                ]
              : []),
          ]}
        />
      </div>

      <div className="grid-2col">
        {npRun && (
          <ConfusionMatrixHeatmap
            title={`NumPy 手写版混淆矩阵 (${npRun.run_id})`}
            accentVar="var(--accent-numpy)"
            matrix={npRun.metrics.confusion_matrix}
            classSubjectIds={npRun.protocol.class_subject_ids}
            probeClassIndices={npRun.protocol.probe_class_indices}
            perSubjectMetrics={npRun.metrics.per_subject_metrics}
          />
        )}
        {ptRun && (
          <ConfusionMatrixHeatmap
            title={`PyTorch 工程版混淆矩阵 (${ptRun.run_id})`}
            accentVar="var(--accent-pytorch)"
            matrix={ptRun.metrics.confusion_matrix}
            classSubjectIds={ptRun.protocol.class_subject_ids}
            probeClassIndices={ptRun.protocol.probe_class_indices}
            perSubjectMetrics={ptRun.metrics.per_subject_metrics}
          />
        )}
      </div>
    </div>
  );
}
```

#### 5.4.8 `frontend/src/components/InferencePlaygroundView.tsx`（实时人脸推理实验室）
```tsx
import { AlertTriangle, CheckCircle2, Sparkles, Upload } from "lucide-react";
import { useRef, useState } from "react";
import { ApiClientError, type DnnApiClient } from "../api/client";
import type {
  InferenceResponseDto,
  RunSummaryDto,
  SampleFaceItemDto,
} from "../types/api";

interface InferencePlaygroundViewProps {
  apiClient: DnnApiClient;
  samples: SampleFaceItemDto[];
  runs: RunSummaryDto[];
}

const MAX_UPLOAD_BYTES = 5 * 1024 * 1024;

export function InferencePlaygroundView({
  apiClient,
  samples,
  runs,
}: InferencePlaygroundViewProps) {
  const [compareBoth, setCompareBoth] = useState<boolean>(true);
  const [selectedRunId, setSelectedRunId] = useState<string>("");
  const [topK, setTopK] = useState<number>(5);
  const [selectedSample, setSelectedSample] = useState<SampleFaceItemDto | null>(null);
  const [localPreviewUrl, setLocalPreviewUrl] = useState<string | null>(null);
  const [results, setResults] = useState<InferenceResponseDto[]>([]);
  const [inferring, setInferring] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<{ code: string; message: string } | null>(null);
  const [dragging, setDragging] = useState<boolean>(false);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const executeInference = async (
    file: File | Blob,
    filename: string,
    groundTruthSample: SampleFaceItemDto | null,
  ) => {
    setErrorMsg(null);
    if (file.size === 0) {
      setErrorMsg({ code: "EMPTY_FILE", message: "所选图片文件为空（0 字节）。" });
      return;
    }
    if (file.size > MAX_UPLOAD_BYTES) {
      setErrorMsg({
        code: "PAYLOAD_TOO_LARGE",
        message: `图片大小 (${(file.size / 1024 / 1024).toFixed(2)} MB) 超过 5 MB 安全上限。`,
      });
      return;
    }

    setInferring(true);
    setSelectedSample(groundTruthSample);
    try {
      if (compareBoth) {
        const [npRes, ptRes] = await Promise.all([
          apiClient.inferFace({ file, filename, engine: "numpy_mlp", topK }),
          apiClient.inferFace({ file, filename, engine: "pytorch_mlp", topK }),
        ]);
        setResults([npRes, ptRes]);
      } else {
        const single = await apiClient.inferFace({
          file,
          filename,
          runId: selectedRunId || undefined,
          topK,
        });
        setResults([single]);
      }
    } catch (err) {
      setResults([]);
      if (err instanceof ApiClientError) {
        setErrorMsg({ code: err.code, message: err.message });
      } else {
        setErrorMsg({
          code: "UNEXPECTED_ERROR",
          message: err instanceof Error ? err.message : "推理请求失败",
        });
      }
    } finally {
      setInferring(false);
    }
  };

  const handleLocalFile = (file: File) => {
    const objectUrl = URL.createObjectURL(file);
    setLocalPreviewUrl((prev) => {
      if (prev) URL.revokeObjectURL(prev);
      return objectUrl;
    });
    void executeInference(file, file.name, null);
  };

  const handleSampleClick = async (sample: SampleFaceItemDto) => {
    setErrorMsg(null);
    setInferring(true);
    try {
      const blob = await apiClient.fetchSampleBlob(sample.sample_id);
      setLocalPreviewUrl(`data:image/png;base64,${sample.preview_png_base64}`);
      await executeInference(blob, `${sample.sample_id}.png`, sample);
    } catch (err) {
      setInferring(false);
      if (err instanceof ApiClientError) {
        setErrorMsg({ code: err.code, message: err.message });
      }
    }
  };

  return (
    <div className="grid-2col">
      <div className="card" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div>
          <h2 className="card-title">
            <Sparkles size={18} style={{ color: "var(--accent-numpy)" }} />
            实时人脸推理实验室（Inference Playground）
          </h2>
          <p className="card-subtitle">
            上传本地人脸图像或点击内置标准样本，实时校验 SHA-256 产物并运行 64×64 灰度特征推理
          </p>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem", alignItems: "center" }}>
          <label style={{ display: "flex", alignItems: "center", gap: "0.4rem", fontSize: "0.82rem" }}>
            <input
              type="checkbox"
              checked={compareBoth}
              onChange={(e) => setCompareBoth(e.target.checked)}
            />
            <strong>双引擎同图并发对比 (NumPy vs PyTorch)</strong>
          </label>

          {!compareBoth && (
            <select
              className="select-input mono"
              value={selectedRunId}
              onChange={(e) => setSelectedRunId(e.target.value)}
              aria-label="选择目标运行模型"
            >
              <option value="">自动选择最新 COMPLETED 运行</option>
              {runs.map((r) => (
                <option key={r.run_id} value={r.run_id}>
                  {r.run_id} ({r.engine}, acc={(r.primary_accuracy * 100).toFixed(1)}%)
                </option>
              ))}
            </select>
          )}

          <label style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
            Top-K:{" "}
            <select
              className="select-input"
              value={topK}
              onChange={(e) => setTopK(Number(e.target.value))}
            >
              {[3, 5, 8, 10].map((k) => (
                <option key={k} value={k}>
                  Top-{k}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div
          className={`dropzone ${dragging ? "dragging" : ""}`}
          role="button"
          tabIndex={0}
          onClick={() => fileInputRef.current?.click()}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") fileInputRef.current?.click();
          }}
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            const f = e.dataTransfer.files?.[0];
            if (f) handleLocalFile(f);
          }}
        >
          <Upload size={26} style={{ color: "var(--accent-numpy)", marginBottom: "0.35rem" }} />
          <div style={{ fontWeight: 600, fontSize: "0.88rem" }}>
            拖拽人脸图片至此，或点击选择本地文件
          </div>
          <div className="card-subtitle">
            支持 PNG / JPEG / PGM / BMP · 单文件上限 5 MB · 后端自动完成灰度化与双线性重采样
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/png,image/jpeg,image/bmp,image/x-portable-graymap"
            style={{ display: "none" }}
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) handleLocalFile(f);
              e.target.value = "";
            }}
          />
        </div>

        <div>
          <div
            style={{
              fontSize: "0.78rem",
              fontWeight: 600,
              color: "var(--text-secondary)",
              marginBottom: "0.5rem",
            }}
          >
            内置标准库测试人脸（一键点击即走真实 `/api/v1/infer` 上传推理链路）：
          </div>
          {samples.length === 0 ? (
            <p className="card-subtitle">暂无本地缓存样本（执行一次 dnn compare 后自动就绪）。</p>
          ) : (
            <div className="sample-strip">
              {samples.map((s) => (
                <button
                  key={s.sample_id}
                  type="button"
                  className={`sample-thumb-btn ${
                    selectedSample?.sample_id === s.sample_id ? "selected" : ""
                  }`}
                  disabled={inferring}
                  onClick={() => void handleSampleClick(s)}
                >
                  <img
                    src={`data:image/png;base64,${s.preview_png_base64}`}
                    alt={s.label}
                    width={52}
                    height={52}
                    className="pixel-face"
                  />
                  <span className="mono">{s.subject_id.replace("olivetti_", "s")}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        {errorMsg && (
          <div className="alert-error" role="alert">
            <div style={{ display: "flex", alignItems: "center", gap: "0.45rem", fontWeight: 700 }}>
              <AlertTriangle size={16} />
              <span className="mono">[{errorMsg.code}]</span>
            </div>
            <div style={{ marginTop: "0.25rem" }}>{errorMsg.message}</div>
          </div>
        )}
      </div>

      <div className="card" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div className="card-header" style={{ marginBottom: 0 }}>
          <div>
            <h3 className="card-title">实时推理输出与 64×64 预处理张量预览</h3>
            <p className="card-subtitle">
              {inferring
                ? "正在执行 SHA-256 产物完整性校验与前向传播..."
                : results.length > 0
                  ? `已完成 ${results.length} 个引擎模型的实时 Top-${topK} 置信度预测`
                  : "请选择左侧内置测试人脸或上传本地图片开始推理"}
            </p>
          </div>
        </div>

        {results.length > 0 && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "1rem",
              padding: "0.75rem",
              borderRadius: "9px",
              background: "var(--bg-subtle)",
            }}
          >
            {localPreviewUrl && (
              <div style={{ textAlign: "center" }}>
                <img
                  src={localPreviewUrl}
                  alt="原始输入"
                  width={72}
                  height={72}
                  style={{ objectFit: "cover", borderRadius: 6, border: "1px solid var(--border-strong)" }}
                />
                <div className="card-subtitle" style={{ fontSize: "0.7rem" }}>原始输入</div>
              </div>
            )}
            <div style={{ color: "var(--text-muted)", fontWeight: 700 }}>→</div>
            <div style={{ textAlign: "center" }}>
              <img
                src={`data:image/png;base64,${results[0].preprocessed_preview_png_base64}`}
                alt="64x64 归一化张量"
                width={72}
                height={72}
                className="pixel-face"
              />
              <div className="card-subtitle" style={{ fontSize: "0.7rem" }}>64×64 灰度张量</div>
            </div>
            {selectedSample && (
              <div style={{ marginLeft: "auto", fontSize: "0.8rem" }}>
                <div style={{ color: "var(--text-secondary)" }}>样本真实身份 Ground Truth</div>
                <div className="mono" style={{ fontWeight: 700, fontSize: "0.95rem" }}>
                  {selectedSample.subject_id}
                </div>
              </div>
            )}
          </div>
        )}

        <div style={{ display: "flex", flexDirection: "column", gap: "0.9rem" }}>
          {results.map((res) => {
            const isNumpy = res.engine === "numpy_mlp";
            const accent = isNumpy ? "var(--accent-numpy)" : "var(--accent-pytorch)";
            const hitTruth =
              selectedSample !== null &&
              String(res.predicted_subject_id) === selectedSample.subject_id;
            return (
              <div
                key={res.run_id}
                style={{
                  border: "1px solid var(--border-subtle)",
                  borderRadius: "10px",
                  padding: "0.9rem 1rem",
                  background: "var(--bg-subtle)",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    flexWrap: "wrap",
                    justifyContent: "space-between",
                    alignItems: "center",
                    gap: "0.5rem",
                    marginBottom: "0.65rem",
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                    <span className={`badge ${isNumpy ? "badge-numpy" : "badge-pytorch"}`}>
                      {isNumpy ? "NumPy 手写版" : "PyTorch 工程版"}
                    </span>
                    <span className="mono" style={{ fontSize: "0.74rem", color: "var(--text-secondary)" }}>
                      {res.run_id}
                    </span>
                  </div>
                  <span className="mono" style={{ fontSize: "0.76rem", color: "var(--text-secondary)" }}>
                    延迟 {res.latency_ms.toFixed(2)} ms
                  </span>
                </div>

                <div
                  style={{
                    display: "flex",
                    alignItems: "baseline",
                    justifyContent: "space-between",
                    marginBottom: "0.65rem",
                  }}
                >
                  <div>
                    <span style={{ fontSize: "0.78rem", color: "var(--text-secondary)" }}>
                      Top-1 预测身份：
                    </span>
                    <strong className="mono" style={{ fontSize: "1.15rem", color: accent }}>
                      {String(res.predicted_subject_id)}
                    </strong>{" "}
                    <span className="mono" style={{ fontSize: "0.85rem" }}>
                      ({(res.confidence * 100).toFixed(2)}%)
                    </span>
                  </div>
                  {selectedSample && (
                    <span className={`badge ${hitTruth ? "badge-ok" : ""}`}>
                      <CheckCircle2 size={13} />
                      {hitTruth ? "命中真实人物" : "与样本标签不同"}
                    </span>
                  )}
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: "0.4rem" }}>
                  {res.top_k.map((item) => (
                    <div
                      key={item.rank}
                      className="tabular"
                      style={{
                        display: "grid",
                        gridTemplateColumns: "32px 110px 1fr 62px",
                        alignItems: "center",
                        gap: "0.5rem",
                        fontSize: "0.77rem",
                      }}
                    >
                      <span className="mono" style={{ color: "var(--text-muted)" }}>
                        #{item.rank}
                      </span>
                      <span className="mono">{item.subject_id}</span>
                      <div className="prob-bar-track">
                        <div
                          className="prob-bar-fill"
                          style={{
                            width: `${Math.max(1.5, item.confidence * 100).toFixed(1)}%`,
                            background: item.rank === 1 ? accent : "var(--text-muted)",
                          }}
                        />
                      </div>
                      <span className="mono" style={{ textAlign: "right" }}>
                        {(item.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
```

#### 5.4.9 `frontend/src/App.tsx`（顶层应用导航外壳与双主题控制）
```tsx
import {
  Activity,
  BarChart3,
  Cpu,
  Database,
  Layers,
  Moon,
  RefreshCw,
  Sparkles,
  Sun,
} from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { ApiClientError, DnnApiClient, defaultApiClient } from "./api/client";
import { ComparisonDashboardView } from "./components/ComparisonDashboardView";
import { InferencePlaygroundView } from "./components/InferencePlaygroundView";
import { OverviewTasksView } from "./components/OverviewTasksView";
import { RunsExplorerView } from "./components/RunsExplorerView";
import type {
  ComparisonDetailDto,
  ComparisonSummaryDto,
  HealthResponseDto,
  RunSummaryDto,
  SampleFaceItemDto,
  TaskSpecDto,
} from "./types/api";

export type ActiveTab = "comparison" | "playground" | "runs" | "overview";

interface AppProps {
  apiClient?: DnnApiClient;
}

export function App({ apiClient = defaultApiClient }: AppProps) {
  const [activeTab, setActiveTab] = useState<ActiveTab>("comparison");
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const [health, setHealth] = useState<HealthResponseDto | null>(null);
  const [tasks, setTasks] = useState<TaskSpecDto[]>([]);
  const [comparisons, setComparisons] = useState<ComparisonSummaryDto[]>([]);
  const [activeComparison, setActiveComparison] = useState<ComparisonDetailDto | null>(null);
  const [runs, setRuns] = useState<RunSummaryDto[]>([]);
  const [samples, setSamples] = useState<SampleFaceItemDto[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [globalError, setGlobalError] = useState<string | null>(null);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  const loadBootstrapData = useCallback(async () => {
    setLoading(true);
    setGlobalError(null);
    try {
      const [healthRes, tasksRes, cmpListRes, runsRes, samplesRes] = await Promise.all([
        apiClient.getHealth(),
        apiClient.listTasks(),
        apiClient.listComparisons({ limit: 20 }),
        apiClient.listRuns({ limit: 50 }),
        apiClient.listSamples(12),
      ]);
      setHealth(healthRes);
      setTasks(tasksRes.items);
      setComparisons(cmpListRes.items);
      setRuns(runsRes.items);
      setSamples(samplesRes.items);

      if (cmpListRes.items.length > 0) {
        const latest = await apiClient.getLatestComparison();
        setActiveComparison(latest);
      } else {
        setActiveComparison(null);
      }
    } catch (err) {
      if (err instanceof ApiClientError && err.statusCode === 404) {
        setActiveComparison(null);
      } else {
        setGlobalError(
          err instanceof Error
            ? err.message
            : "无法连接 FastAPI 后端服务，请确认已启动 `uv run dnn serve`。",
        );
      }
    } finally {
      setLoading(false);
    }
  }, [apiClient]);

  useEffect(() => {
    void loadBootstrapData();
  }, [loadBootstrapData]);

  const handleSelectComparisonGroup = async (groupId: string) => {
    try {
      const detail = await apiClient.getComparisonDetail(groupId);
      setActiveComparison(detail);
    } catch (err) {
      setGlobalError(err instanceof Error ? err.message : "加载对比组详情失败");
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand-group">
            <div className="brand-mark">
              <Cpu size={20} />
            </div>
            <div>
              <h1 className="brand-title">Deep Neural Network Studio</h1>
              <p className="brand-subtitle">
                浅层人脸识别双引擎对照 (NumPy Handcrafted vs PyTorch) &amp; 统一视觉实验平台
              </p>
            </div>
          </div>

          <nav className="nav-tabs" aria-label="主工作区导航">
            <button
              type="button"
              className={`nav-tab ${activeTab === "comparison" ? "active" : ""}`}
              onClick={() => setActiveTab("comparison")}
            >
              <BarChart3 size={15} />
              双引擎对照看板
            </button>
            <button
              type="button"
              className={`nav-tab ${activeTab === "playground" ? "active" : ""}`}
              onClick={() => setActiveTab("playground")}
            >
              <Sparkles size={15} />
              实时推理实验室
            </button>
            <button
              type="button"
              className={`nav-tab ${activeTab === "runs" ? "active" : ""}`}
              onClick={() => setActiveTab("runs")}
            >
              <Database size={15} />
              实验历史台账
            </button>
            <button
              type="button"
              className={`nav-tab ${activeTab === "overview" ? "active" : ""}`}
              onClick={() => setActiveTab("overview")}
            >
              <Layers size={15} />
              总览与扩展架构
            </button>
          </nav>

          <div className="toolbar-actions">
            <span className={`badge ${health?.database_connected ? "badge-ok" : "badge-planned"}`}>
              <Activity size={13} />
              {health
                ? `SQLite 在线 · ${health.total_runs} Runs`
                : loading
                  ? "连接中..."
                  : "后端离线"}
            </span>
            <button
              type="button"
              className="btn"
              onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
              title="切换深色科研风 / 浅色报告截图风"
            >
              {theme === "dark" ? <Sun size={15} /> : <Moon size={15} />}
              {theme === "dark" ? "浅色报告态" : "深色实验室"}
            </button>
            <button
              type="button"
              className="btn"
              onClick={() => void loadBootstrapData()}
              title="刷新实验数据"
            >
              <RefreshCw size={15} />
            </button>
          </div>
        </div>
      </header>

      <main className="main-container">
        {globalError && (
          <div className="alert-error" role="alert">
            <strong>后端服务连接提示：</strong> {globalError}
          </div>
        )}

        {activeTab === "comparison" && (
          <ComparisonDashboardView
            groups={comparisons}
            activeComparison={activeComparison}
            loading={loading}
            onSelectGroup={(gid) => void handleSelectComparisonGroup(gid)}
            onRefresh={() => void loadBootstrapData()}
          />
        )}

        {activeTab === "playground" && (
          <InferencePlaygroundView apiClient={apiClient} samples={samples} runs={runs} />
        )}

        {activeTab === "runs" && <RunsExplorerView apiClient={apiClient} />}

        {activeTab === "overview" && (
          <OverviewTasksView
            health={health}
            tasks={tasks}
            onNavigate={(tab) => setActiveTab(tab)}
          />
        )}
      </main>
    </div>
  );
}
```

### 5.5 Worker 外围组件补齐、自动化测试与文档收官清单
Worker 在原样落盘第 5.4 节核心代码后，需完成以下 5 项装配与验证闭环：
1. **入口与静态外壳补齐（`frontend/index.html`、`src/main.tsx`、`src/vite-env.d.ts`）**：
   - `index.html` 设置中文 `lang="zh-CN"`、`<title>Deep Neural Network Studio — NumPy vs PyTorch 实验与实时推理平台</title>` 与 `#root` 挂载点；`main.tsx` 导入 `./styles/index.css` 并渲染 `<App />`；`vite-env.d.ts` 声明 `VITE_API_BASE_URL?: string`。
2. **`frontend/src/components/RunsExplorerView.tsx`（实验历史台账与运行详情检视器）**：
   - 调用 `apiClient.listRuns({ task_id, engine, dataset_source, limit: 15, offset })` 实现引擎/数据源筛选与上一页/下一页分页表格；
   - 点击任一运行行调用 `apiClient.getRunDetail(runId)`，在详情卡片中完整展示：超参明细（`PCA/Raw`、`hidden_dim`、`activation`、`optimizer`、`learning_rate`、`weight_decay`、`epochs`）、抽样协议（`selected_gallery_subjects` 与 `selected_probe_subjects`）、产物 `artifact_sha256`、一键复制 CLI 复现命令按钮，并直接复用 `ConvergenceChart` 与 `ConfusionMatrixHeatmap` 展示该次运行的曲线与混淆矩阵。
3. **`frontend/src/components/OverviewTasksView.tsx`（总览与双阶段路线图视图）**：
   - 展示 `HealthResponseDto` 系统健康指标卡（服务版本、当前阶段、SQLite 连接状态、累计实验与对比组数）；
   - 遍历 `tasks: TaskSpecDto[]` 渲染双作业卡片：`assgts_1_shallow_face`（绿色 `ACTIVE` 徽章、输入规格 `1×64×64`、支持引擎 `numpy_mlp / pytorch_mlp`、累计运行数与“前往双引擎看板 / 推理实验室”快捷跳转按钮）与 `assgts_2_deep_vision`（`PLANNED · Phase 2 扩展槽` 徽章、输入规格 `3×128×128`、动物/车/建筑物深层网络与基线对比规划说明）；
   - 展示简洁的四层单向架构（`interfaces -> application -> domain <- infra`）与作业 1 核心算法亮点说明卡（零数据泄漏符号对齐 SVD-PCA、手写交叉熵+L2 反向传播 `< 1e-6` 有限差分梯度精度、安全反序列化）。
4. **前端离线自动化测试套件（`frontend/src/__tests__/`）**：
   - `api_client.test.ts`：通过 `vi.spyOn(globalThis, "fetch")` 验证 `/api/v1/health`、`/tasks`、`/runs`（含查询参数编码）、`/comparisons/latest`、`inferFace`（`FormData` 字段校验）及 `ErrorResponseDto`（400/404/409/413/415/422）异常解析为 `ApiClientError`。
   - `app_views.test.tsx`：使用 React 19 `act` + `createRoot` + `jsdom` 注入 mock `DnnApiClient`，验证首屏双引擎对比看板（准确率差值、SVG 收敛曲线、混淆矩阵单元格探针）、切换到实时推理实验室（点击内置样本推理展示 Top-K 与 Ground-Truth 命中标签、错误信封告警框）、切换到实验台账与总览扩展槽（`assgts_2_deep_vision` `PLANNED` 卡片可见）以及深浅主题切换全部通过。
5. **`README.md`（托管块外）与 `AgentContext/BuildAndTest.md` 收官更新**：
   - 在 `README.md` 第 13 行 `<!-- END AGENT_WORKFLOW_KIT:generic:generic -->` **下方**追加作品集级中文主文档：项目简介、核心特性（纯手写 NumPy vs PyTorch 同基准对照 / 四层洁净架构 / 实时推理工作台 / Phase 2 扩展架构）、目录结构、快速启动三步曲（1. `uv sync` + `uv run dnn compare` 训评入库；2. `uv run dnn serve` 启动 FastAPI；3. `npm --prefix frontend install && npm --prefix frontend run dev` 启动前端）以及全栈质量门禁命令；
   - 在 `AgentContext/BuildAndTest.md` 追加前端依赖装配、`typecheck`、`test`、`build` 与开发启动命令。

## 6. File Scope
### Write Boundaries
- CREATE `frontend/**`
- MODIFY `README.md`
- MODIFY `AgentContext/BuildAndTest.md`

### Forbidden
- `src/**`
- `tests/**`
- `pyproject.toml`
- `uv.lock`
- `.python-version`
- `.gitignore`
- `.gitattributes`
- `AGENTS.md`
- `LICENSE`
- `docs/assignments/**`
- `.agents/**`
- `scripts/workflow-cli.py`
- `scripts/workflow_kit/**`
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

### Read Policy
- REPO_READ_ONLY_EXCEPT_SENSITIVE

### Protected Changes
- 本计划锁定 `frontend/package.json` 仅包含第 5.4.1 节列出的 3 个运行时依赖（`react`、`react-dom`、`lucide-react`）与 7 个开发依赖（`typescript`、`vite`、`@vitejs/plugin-react`、`vitest`、`jsdom`、`@types/react`、`@types/react-dom`）；新增任何其他 npm 包必须立即停止并升版重审
- 修改 `README.md` 第 1–13 行 `AGENT_WORKFLOW_KIT` 托管块内部任何字符必须立即停止并恢复
- 修改 `src/**`、`tests/**`、`pyproject.toml`、`uv.lock` 或 `.gitignore` 中任何既有后端与环境文件必须立即停止并报告

## 7. Execution Steps
| # | 前置条件 | 路径/位置 | 操作 | 预期结果 | 检查方式 |
| --- | --- | --- | --- | --- | --- |
| 1 | `Plan-v01.md` 已获 CEO 改为 `APPROVED` 且 `ApprovalRecord.md` 通过 `--for worker` 校验；已切至分支 `ai/GD-2026-0003`（或按 CEO 批准条件） | `frontend/package.json`、`tsconfig.json`、`vite.config.ts`、`index.html` | 按第 5.4.1 节落盘前端工程配置文件与 `index.html`，运行 `npm --prefix frontend install` 完成依赖安装 | `frontend/node_modules/` 与 `frontend/package-lock.json` 生成且无 peer 冲突，`node_modules` 被 Git 自动忽略 | `npm --prefix frontend install` 退出码 0 |
| 2 | Step 1 依赖就绪 | `frontend/src/{vite-env.d.ts,main.tsx,styles/index.css,types/api.ts,api/client.ts}` | 按第 5.4.2–5.4.4 节落盘双主题样式系统、26 个 DTO 类型定义与 `DnnApiClient` | 核心类型层零错误 | `npm --prefix frontend run typecheck` 退出码 0 |
| 3 | Step 2 类型与客户端就绪 | `frontend/src/components/` 与 `frontend/src/App.tsx` | 按第 5.4.5–5.4.9 节落盘 `ConvergenceChart.tsx`、`ConfusionMatrixHeatmap.tsx`、`ComparisonDashboardView.tsx`、`InferencePlaygroundView.tsx`、`App.tsx`，并按第 5.5 节实现 `RunsExplorerView.tsx` 与 `OverviewTasksView.tsx` | 全部四大工作区组件通过严格 TypeScript 编译与 Vite 生产打包 | `npm --prefix frontend run typecheck` 与 `npm --prefix frontend run build` 均退出码 0 |
| 4 | Step 3 构建通过 | `frontend/src/__tests__/` | 按第 5.5 节编写 `api_client.test.ts` 与 `app_views.test.tsx` 离线测试套件并运行 `vitest run` | 全量前端契约与视图交互测试 100% PASS，无未清理 `.tsbuildinfo` | `npm --prefix frontend run test` 退出码 0 |
| 5 | Step 4 前端单测全绿 | 本地回环联调端口、`README.md`、`AgentContext/BuildAndTest.md` | 确保本地 SQLite 已有配对对比运行数据，通过短生命周期受控子进程同时启动 `uv run dnn serve --host 127.0.0.1 --port 18081` 与 Vite 服务（指向 `DNN_BACKEND_URL=http://127.0.0.1:18081`，端口 `15173`），实测前端首页资源及 `/api/v1/{health,tasks,comparisons/latest,samples,infer}` 代理转发全部返回 HTTP 200 后在 `finally` 干净终止双进程；在 `README.md` 托管块下方补齐作品集文档并更新 `AgentContext/BuildAndTest.md` | 前后端代理联调闭环通过，无残留僵尸进程，`doctor .` 与 `status .` 退出码 0 | 运行第 10 章全部验证命令并输出 `ExecutionReport-A01.md` |

## 8. Engineering Rules
- **Preflight 显式路径与视觉证据必填规则**：
  1. Worker 在 `ExecutionReport-A01.md` 的 `Planned Writes` 中必须**逐行写出每个新建/修改文件的完整相对路径**（含 `frontend/package-lock.json` 等全部入库文件，**严禁使用 `{a,b}` 花括号简写或悬空反引号**），确保 `validate --for watchdog` 零未计划改动告警。
  2. 因 `AC-07`（`CEO_MANUAL_ACCEPTANCE`）主证据含 `OBSERVATION`，Worker 在 `ExecutionReport-Axx.md`（及 Watchdog 在 `Acceptance.md`）中必须完整填写非空的 `Visual Purpose`、`Visual Scenario` 与 `Visual Expected` 三行字段（不得填 `NOT APPLICABLE` 或留空）。
- **零后端触碰与托管块红线**：严禁修改 `src/**`、`tests/**`、`pyproject.toml`、`uv.lock`；编辑 `README.md` 前后必须核验第 1–13 行托管块字节未变，`python scripts/workflow-cli.py status .` 必须保持 `modified=0 missing=0 invalid=0`。
- **前端内存与子进程安全**：使用 `URL.createObjectURL` 生成本地上传图片预览时，切换图片或卸载时须调用 `URL.revokeObjectURL` 释放内存；全栈联调烟雾验证启动的 `dnn serve` 与 `vite` 子进程必须在 `try...finally` 中确定性终止并等待回收，严禁遗留后台端口监听进程。
- **严谨空状态与错误呈现**：严禁对可能为空的后端字段做不安全非空断言（`!`）；所有 API 错误必须展示 `ApiClientError` 解析出的 `code` 与 `message`，禁止吞异常或白屏崩溃。

## 9. Acceptance Criteria
| AC | Class | Executor | Criterion | Primary Evidence |
| --- | --- | --- | --- | --- |
| AC-01 | WORKER_AUTOMATABLE | WORKER | 工作流完整性与后端零回归门禁：`python scripts/workflow-cli.py doctor .` 与 `status .` 退出码均为 0（`README.md` 与 `.gitignore` 托管块 `modified=0 missing=0 invalid=0`）；`git diff` 证实 `src/**`、`tests/**`、`pyproject.toml`、`uv.lock` 零改动，且既有后端 `uv run pytest -v`（34 个用例）100% 回归通过。 | COMMAND+EXIT_CODE+TEST_RESULT+DIFF |
| AC-02 | WORKER_AUTOMATABLE | WORKER | 前端精简依赖装配与严格 TypeScript 门禁：`frontend/package.json` 严格仅含批准的 3 个运行时依赖与 7 个开发依赖，`npm --prefix frontend install` 退出码 0；`npm --prefix frontend run typecheck`（`tsc --noEmit`，`strict: true`）0 error 退出码 0，且工作区无 `*.tsbuildinfo` 残留文件。 | COMMAND+EXIT_CODE+LOG |
| AC-03 | WORKER_AUTOMATABLE | WORKER | 前端生产构建门禁：`npm --prefix frontend run build` 退出码 0，成功在 `frontend/dist/` 产出静态资源包且 `frontend/node_modules/` 与 `frontend/dist/` 均被 `.gitignore` 正确忽略。 | COMMAND+EXIT_CODE+LOG |
| AC-04 | WORKER_AUTOMATABLE | WORKER | 前端离线自动化契约与组件测试门禁：`npm --prefix frontend run test`（`vitest run`）100% PASS（0 failed），覆盖 `DnnApiClient` 全部路由与 `ErrorResponseDto`（400/404/409/413/415/422）解析、以及四大工作区视图（双引擎对比看板 + SVG 收敛曲线 + 混淆矩阵探针、实时推理实验室、实验历史台账、总览与 Phase 2 `PLANNED` 扩展槽）和深浅主题切换。 | COMMAND+EXIT_CODE+TEST_RESULT |
| AC-05 | WORKER_AUTOMATABLE | WORKER | 前后端真实回环代理联调烟雾验证：通过短生命周期受控双子进程同时启动 `uv run dnn serve` 与 Vite 前端服务（通过 `/api` 代理连接后端），实测通过前端端口请求首页 HTML 及代理路径 `/api/v1/health`、`/api/v1/tasks`、`/api/v1/comparisons/latest`、`/api/v1/samples` 与 `POST /api/v1/infer` 全部返回 HTTP 200，且双进程在验证后干净终止无残留。 | COMMAND+EXIT_CODE+RUNTIME_OUTPUT |
| AC-06 | WORKER_AUTOMATABLE | WORKER | 作品集 `README.md` 与 `BuildAndTest.md` 收官门禁：`README.md` 在托管块外完整补齐项目架构、双阶段路线图、CLI 训评与前后端启动文档；`AgentContext/BuildAndTest.md` 已登记经实测的 `npm --prefix frontend` 安装、类型检查、测试、构建与启动命令。 | COMMAND+EXIT_CODE+DIFF |
| AC-07 | CEO_MANUAL_ACCEPTANCE | CEO | CEO 在浏览器打开前端界面审阅整体作品集视觉质感（深色科研实验室风与浅色报告截图风切换、双引擎收敛曲线与混淆矩阵交互、内置样本一键测与本地图片双引擎同图实时推理体验），确认达到对外开源展示与课程作业演示标准。 | OBSERVATION+RUNTIME_OUTPUT |

## 10. Test Plan
| AC | Command / Action | CWD | Expected |
| --- | --- | --- | --- |
| AC-01 | `python scripts/workflow-cli.py doctor . ; python scripts/workflow-cli.py status . ; uv run pytest -v` | `.` | 全部 exit 0；`status` 报告 `modified=0 missing=0 invalid=0`；后端 `34 passed` 零回归 |
| AC-02 | `npm --prefix frontend install ; npm --prefix frontend run typecheck` | `.` | 全部 exit 0，0 TypeScript error，无 `.tsbuildinfo` 未跟踪文件 |
| AC-03 | `npm --prefix frontend run build ; git status --short` | `.` | `build` exit 0，`git status --short` 不出现 `frontend/node_modules` 或 `frontend/dist` |
| AC-04 | `npm --prefix frontend run test` | `.` | `vitest run` exit 0，API 契约测试与四大视图组件测试全部 PASS |
| AC-05 | 在受控脚本 `try...finally` 中启动 `uv run dnn serve --host 127.0.0.1 --port 18081` 与 `DNN_BACKEND_URL=http://127.0.0.1:18081 npm --prefix frontend run dev -- --port 15173`，通过 `httpx` 向 `http://127.0.0.1:15173` 请求 `/`、`/api/v1/health`、`/api/v1/tasks`、`/api/v1/comparisons/latest`、`/api/v1/samples` 与 `POST /api/v1/infer` 后终止双进程 | `.` | 前端首页与全部经 Vite 代理转发的 `/api/v1/*` 请求均返回 200 OK，双子进程干净回收 |
| AC-06 | `python scripts/workflow-cli.py status . ; git diff -- README.md AgentContext/BuildAndTest.md` | `.` | `status` exit 0；`README.md` 托管块未变且外部文档完整，`BuildAndTest.md` 包含前端门禁命令 |
| AC-07 | CEO 启动 `uv run dnn serve` 与 `npm --prefix frontend run dev`，在浏览器访问 `http://127.0.0.1:5173` 体验四大工作区、主题切换与实时推理并审阅 `Acceptance.md` | `.` | CEO 确认视觉交互达到工业级作品集标准并签收 Phase 1 |

## 11. Risks
| 风险 | 影响 | 概率 | 缓解 |
| --- | --- | --- | --- |
| React 19 下引入旧版第三方图表或测试库引发 `npm ERESOLVE` 依赖冲突 | 高（阻塞 `npm install`） | 低 | 已在 5.4.1 节剔除全部重型图表库与 `@testing-library/*`，仅保留 10 个原生兼容 React 19 的核心包，图表采用零依赖原生 `<svg>`，测试采用 React 19 原生 `act` + `createRoot`。 |
| Windows 下联调验证启动的 `vite`（`npm.cmd` 包装子进程树）终止不彻底残留端口占用 | 中（阻塞后续复测） | 中 | 联调测试脚本可直接启动 `node frontend/node_modules/vite/bin/vite.js --host 127.0.0.1 --port 15173`（避免 `cmd.exe` 二级孤儿进程），并在 `finally` 中确定性 `terminate()/kill()`。 |
| 编辑 `README.md` 时误删改顶部 13 行 `AGENT_WORKFLOW_KIT` 托管块导致 `status/doctor` 失败 | 高（破坏套件完整性） | 低 | 严格只在第 13 行 `<!-- END AGENT_WORKFLOW_KIT:generic:generic -->` 之后追加内容，并在 `AC-01` / `AC-06` 双重运行 `workflow-cli.py status .` 校验。 |
| 本地数据库尚未执行 `dnn compare` 时打开首页触发 `/comparisons/latest` 404 导致白屏 | 中（首次启动体验受损） | 低 | `App.tsx` 与 `ComparisonDashboardView.tsx` 已对 404 空库态做专门捕获，平滑渲染带一键复制 CLI 命令的引导卡片。 |

## 12. Rollback
- **基线坐标**：分支 `main`，Base Commit `2e0f1799711b4c17d6c27500d31548684c797a70`（保留工作流文件 `AgentContext/ProjectBoard.md` 与 `AgentContext/Tasks/GD-2026-0003/`）。
- **精确无损回滚步骤（不覆盖用户未提交工作流文件）**：
  1. 恢复本单修改的已跟踪文件：
     `git checkout -- README.md AgentContext/BuildAndTest.md`
  2. 删除新建的 `frontend/` 目录（PowerShell）：
     `Remove-Item -Recurse -Force -ErrorAction SilentlyContinue frontend`
  3. 验证回滚基线：运行 `python scripts/workflow-cli.py doctor .`、`python scripts/workflow-cli.py status .` 与 `uv run pytest -v`（期望 `34 passed`）。

## 13. Open Questions
- **阻塞问题**：无（后端 10 条 `/api/v1/*` 契约已冻结验收，前端类型、双主题设计系统与核心可视化代码已完整内嵌锁定）。
- **非阻塞假设 1（视觉主题与语言策略）**：默认启用深色科研实验室主题（Dark Lab），并在顶部工具栏内置一键切换浅色学术报告主题（Light Academic，方便白底论文/实验报告截图）；界面采用“中文主标签 + 关键工程指标英文对照”专业排版。
- **非阻塞假设 2（双引擎同图并发对比推理）**：在 `InferencePlaygroundView` 中默认开启“双引擎同图并发对比”（向后端并发发送 `engine=numpy_mlp` 与 `engine=pytorch_mlp` 两次 `POST /api/v1/infer` 请求），取消勾选即可切换为选择任意特定 `run_id` 的单模型推理，无需后端任何改动即可实现极具视觉说服力的实时横向对比。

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
