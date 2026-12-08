# ProjectOverview — Deep-Neural-Network

> 可信度标记：VERIFIED / OBSERVED / INFERRED / UNKNOWN / STALE

| 项目 | 当前值 | 证据 |
| --- | --- | --- |
| 项目名 | Deep-Neural-Network (`deep_neural_network`) | VERIFIED (`AgentContext/WorkflowProfile.toml`) |
| 目标平台 | Windows 11 x86_64 (Python 3.13.9 / uv 0.11.19 + Node.js v24.15.0) | VERIFIED (`GD-2026-0001`) |
| 技术栈 | Python + NumPy + PyTorch + SQLite (WAL) + CLI (`dnn`) + FastAPI (`/api/v1/*`) + React 19 / TypeScript / Vite | VERIFIED (`GD-2026-0001`–`0003`) |
| 稳定版本 | Phase 1 全栈闭环已验收 (`GD-2026-0001` / `0002` / `0003`) | VERIFIED (`Acceptance.md`) |

## 目标

构建面向对外展示的统一神经网络实验框架与全栈作品集展示台，分两阶段推进：
- **Phase 1（作业 1：浅层人脸识别 + 全栈展示台）**：
  - Phase 1A (`GD-2026-0001`, ACCEPTED)：统一核心四层框架（预留 Phase 2 扩展槽）+ 作业 1 NumPy 纯手写浅层网络与 PyTorch 工程版双实现对照 + SQLite 持久化 + `dnn` CLI。
  - Phase 1B (`GD-2026-0002`, ACCEPTED)：FastAPI 只读实验看板与实时单图推理后端（`/api/v1/*`、10 条路由、OpenAPI 3.1、Vite CORS）。
  - Phase 1C (`GD-2026-0003`, ACCEPTED)：React + TypeScript + Vite 作品集展示与实时推理前端（四大工作区视图、深浅双主题、`README.md` 展示文档）。
- **Phase 2（作业 2：深层网络图像识别）**：复用核心框架、SQLite 与展示台，激活 `assgts_2_deep_vision` 扩展槽。

## 边界与 Non-goals

- 不做线下同学照片样本采集（以公开标准人脸库为主，支持统一本地目录离线切换）。
- Phase 1 不做前端在线训练触发、异步训练队列、WebSocket 日志流或在线标注管理；训练与评测统一走 CLI 并入库 SQLite。
- 视频演示录制与课程实验报告成品排版延后处理。
