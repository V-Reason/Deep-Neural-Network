# Dependencies — Deep-Neural-Network

| 依赖 | 版本 | 用途 | 来源 / 批准 |
| --- | --- | --- | --- |
| `python` | `>=3.12,<3.14` (`.python-version`: `3.13.9`) | 项目运行环境（由 `uv` 隔离管理 `.venv`） | `GD-2026-0001` APPROVED |
| `numpy` | `>=2.1,<3.0` | 核心数值计算、手写浅层 MLP 与 SVD-PCA | `GD-2026-0001` APPROVED |
| `pillow` | `>=11.0,<13.0` | 图像读取、灰度化、缩放与 PNG Base64 预览编码 | `GD-2026-0001` APPROVED |
| `scikit-learn` | `>=1.6,<2.0` | AT&T Olivetti Faces 标准数据集拉取与缓存支持 | `GD-2026-0001` APPROVED |
| `torch` | `>=2.6,<3.0` | PyTorch 同构浅层网络引擎（支持 `device="auto"`） | `GD-2026-0001` APPROVED |
| `fastapi` | `>=0.115,<1.0` | `/api/v1/*` 只读看板与实时单图推理 REST API 框架 | `GD-2026-0002` APPROVED |
| `pydantic` | `>=2.9,<3.0` | API 强类型 DTO 与错误信封序列化模型 | `GD-2026-0002` APPROVED |
| `uvicorn` | `>=0.32,<1.0` | ASGI 服务运行时（`dnn serve`） | `GD-2026-0002` APPROVED |
| `python-multipart` | `>=0.0.18,<1.0` | `POST /api/v1/infer` 图片 `multipart/form-data` 上传解析 | `GD-2026-0002` APPROVED |
| `pytest` (dev) | `>=8.3,<10.0` | 全量离线单元与集成测试门禁 | `GD-2026-0001` APPROVED |
| `ruff` (dev) | `>=0.9,<1.0` | 代码检查与格式化门禁 | `GD-2026-0001` APPROVED |
| `mypy` (dev) | `>=1.14,<2.0` | 严格静态类型检查门禁 | `GD-2026-0001` APPROVED |
| `httpx` (dev) | `>=0.28,<1.0` | FastAPI `TestClient` 离线集成测试与 ASGI 烟雾请求客户端 | `GD-2026-0002` APPROVED |
| `react` / `react-dom` / `lucide-react` (frontend) | `frontend/package.json` 锁定 | Phase 1C 展示前端 UI 运行时与图标库 | `GD-2026-0003` APPROVED |
| `typescript` / `vite` / `@vitejs/plugin-react` / `vitest` / `jsdom` / `@types/react` / `@types/react-dom` (frontend dev) | `frontend/package.json` 锁定 | 前端严格类型检查、构建打包与离线单元/组件测试 | `GD-2026-0003` APPROVED |

新增依赖、修改包清单或切换框架必须作为 Protected Change 重新审批（例如 Phase 2 切换 PyTorch CUDA Wheel 或新增深度学习依赖须在对应任务中单独审批）。
