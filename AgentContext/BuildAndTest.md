# BuildAndTest — Deep-Neural-Network

## 机器门禁

```bash
# 1. 工作流完整性与状态校验
python scripts/workflow-cli.py doctor .
python scripts/workflow-cli.py status .

# 2. 环境装配与锁定校验
uv sync --frozen

# 3. 静态质量与严格类型检查
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy src tests

# 4. 全量离线自动化测试（AST 边界 / 数值梯度 / 抽样与零泄漏 / 双引擎 / CLI+SQLite / FastAPI 契约）
uv run pytest -v
uv run pytest tests/integration/test_fastapi_api.py -v

# 5. 核心 CLI 端到端闭环命令
uv run dnn tasks --format json
uv run dnn export-offline-sample --out-dir data/samples/offline_faces --num-subjects 15 --images-per-subject 10 --seed 42
uv run dnn compare --dataset-source directory --data-dir data/samples/offline_faces --seed 42 --gallery-size 12 --probe-size 8 --format json
uv run dnn compare --dataset-source olivetti --seed 42 --gallery-size 12 --probe-size 8 --format json
uv run dnn runs --format table
uv run dnn infer --image data/samples/offline_faces/s00/img_00.png --top-k 5 --format json

# 6. FastAPI 只读看板与实时单图推理服务启动
uv run dnn serve --host 127.0.0.1 --port 8000

# 7. 前端装配、严格类型检查、离线测试、生产构建与开发服务启动（Phase 1C）
npm --prefix frontend install
npm --prefix frontend run typecheck
npm --prefix frontend run test
npm --prefix frontend run build
npm --prefix frontend run dev
npm --prefix frontend run preview
```

## 证据

命令、退出码、测试日志、Diff、Manifest、SHA-256 和可读取运行输出优先。
