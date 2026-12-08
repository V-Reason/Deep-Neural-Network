# Dependencies — Deep-Neural-Network

| 依赖 | 版本 | 用途 | 来源 / 批准 |
| --- | --- | --- | --- |
| `python` | `>=3.12,<3.14` (`.python-version`: `3.13.9`) | 项目运行环境（由 `uv` 隔离管理 `.venv`） | `GD-2026-0001` APPROVED |
| `numpy` | `>=2.1,<3.0` | 核心数值计算、手写浅层 MLP 与 SVD-PCA | `GD-2026-0001` APPROVED |
| `pillow` | `>=11.0,<13.0` | 图像读取、灰度化、缩放与 PNG Base64 预览编码 | `GD-2026-0001` APPROVED |
| `scikit-learn` | `>=1.6,<2.0` | AT&T Olivetti Faces 标准数据集拉取与缓存支持 | `GD-2026-0001` APPROVED |
| `torch` | `>=2.6,<3.0` | PyTorch 同构浅层网络引擎（支持 `device="auto"`） | `GD-2026-0001` APPROVED |
| `pytest` (dev) | `>=8.3,<10.0` | 全量离线单元与集成测试门禁 | `GD-2026-0001` APPROVED |
| `ruff` (dev) | `>=0.9,<1.0` | 代码检查与格式化门禁 | `GD-2026-0001` APPROVED |
| `mypy` (dev) | `>=1.14,<2.0` | 严格静态类型检查门禁 | `GD-2026-0001` APPROVED |

新增依赖、修改包清单或切换框架必须作为 Protected Change 重新审批（例如 Phase 1B 引入 `fastapi`/`uvicorn`/`python-multipart`/`httpx` 须在 `GD-2026-0002` 中单独审批）。
