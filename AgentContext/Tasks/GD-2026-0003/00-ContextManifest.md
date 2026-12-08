# 00-ContextManifest — GD-2026-0003

- Workflow Version: v4.0
- Project Profile: core@4.0.0 + generic@4.0.0
- Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
- Task ID: GD-2026-0003
- Base Commit: 2e0f1799711b4c17d6c27500d31548684c797a70
- Baseline Generated At: 2026-12-08T13:11:38+08:00
- Baseline Generation Mode: baseline
- Chat Safe: ON
- Budget Limit: 150000
- Need Files Rounds: 0

## Token Budget

| 层级 | 估算 Token | 预算/状态 |
| --- | ---: | --- |
| L1 | 853 | 不在 4,096–8,000 隐式缓存甜点区 |
| L2 | 2155 | 模块层建议 ≤ 30,000 |
| L3 | 1524 | 代码层建议 ≤ 100,000 |
| Total | 4532 | 未超过 150000 |

> Token 为启发式估算：每个 CJK 字符计 1，其余非空白字符合计 ÷ 4 后向上取整。

## File Mapping

| 暂存名 | 层级 | 原路径 | 估算 Token | SHA-256 |
| --- | --- | --- | ---: | --- |
| `L1-ProjectOverview.md` | L1 | `AgentContext/ProjectOverview.md` | 466 | 57719cfdbc149cc132022af25e24f19023d3ee14de2834b3b4d346602dfc8506 |
| `L1-CodingStandards.md` | L1 | `AgentContext/CodingStandards.md` | 71 | c801b44337a7e19f9ba32fb1bab2362748f49d060b517bbbea78f480e8d7de79 |
| `L1-BuildAndTest.md` | L1 | `AgentContext/BuildAndTest.md` | 316 | ada5d5e74daf11e9b48a68bb625e8ae47cd531c53a71ff36c92e9dae7fb2c0e4 |
| `L2-ProjectBoard.md` | L2 | `AgentContext/ProjectBoard.md` | 268 | c32d072fddea7f9ce459cea22a0ed76257f83789a5faeffef57d56814464a50c |
| `L2-Architecture.md` | L2 | `AgentContext/Architecture.md` | 624 | 0266367c803636e6594ba378f66863c6902a46a0834e5d098090cb68bdc44186 |
| `L2-ModuleMap.md` | L2 | `AgentContext/ModuleMap.md` | 827 | 0a5c4a50bd8ed68ed89fbe4be7bfc95412da36926ec5a1b9673f4ff62d53a950 |
| `L2-Dependencies.md` | L2 | `AgentContext/Dependencies.md` | 436 | 8775cbde9724fd3ba0fa90f3a123ec3cf8cc7a13d245d898ebf1ee1d6c9d0121 |
| `L3-git-recent-context.txt` | L3 | `git:recent` | 1524 | 54cbac58100da1d8a612af031539790a46b389ecc2c60d5fd2a792d2635703f5 |

## Project Tree Summary

```text
.gitattributes
.gitignore
.python-version
AGENTS.md
AgentContext/
AgentContext/AgentReadme.md
AgentContext/Architecture.md
AgentContext/BuildAndTest.md
AgentContext/CodingStandards.md
AgentContext/DecisionLog.md
AgentContext/Dependencies.md
AgentContext/Evidence/
AgentContext/Evidence/.gitkeep
AgentContext/KnownIssues.md
AgentContext/Metrics.md
AgentContext/ModuleMap.md
AgentContext/ProjectBoard.md
AgentContext/ProjectOverview.md
AgentContext/RoleModelPolicy.md
AgentContext/Tasks/
AgentContext/Tasks/.gitkeep
AgentContext/Tasks/GD-2026-0001/
AgentContext/Tasks/GD-2026-0002/
AgentContext/Tasks/GD-2026-0003/
AgentContext/Tasks/Templates/
AgentContext/WorkflowLock.toml
AgentContext/WorkflowProfile.toml
LICENSE
README.md
data/
data/artifacts/
data/artifacts/run_20261208_041312_numpy_mlp_b5498a/
data/artifacts/run_20261208_041314_pytorch_mlp_82c3b0/
data/artifacts/run_20261208_041341_numpy_mlp_623ec5/
data/artifacts/run_20261208_041343_pytorch_mlp_1fe5ee/
data/artifacts/run_20261208_041828_numpy_mlp_d69f8b/
data/artifacts/run_20261208_041830_pytorch_mlp_ebac61/
data/artifacts/run_20261208_041834_numpy_mlp_5ad41e/
data/artifacts/run_20261208_041836_pytorch_mlp_0631a2/
data/cache/
data/cache/olivetti_faces.npz
data/cache/sklearn_cache/
data/experiments.sqlite3
data/samples/
data/samples/offline_faces/
docs/
docs/assignments/
docs/assignments/assgts_1.md
docs/assignments/assgts_2.md
pyproject.toml
scripts/
scripts/workflow-cli.py
scripts/workflow_kit/
scripts/workflow_kit/__init__.py
scripts/workflow_kit/assembly.py
scripts/workflow_kit/cli.py
scripts/workflow_kit/commands.py
scripts/workflow_kit/errors.py
scripts/workflow_kit/lifecycle.py
scripts/workflow_kit/lockfile.py
scripts/workflow_kit/merge.py
scripts/workflow_kit/profile.py
scripts/workflow_kit/repl.py
scripts/workflow_kit/stage_context.py
scripts/workflow_kit/status.py
scripts/workflow_kit/ui.py
scripts/workflow_kit/validate_handover.py
src/
src/deep_neural_network/
src/deep_neural_network/__init__.py
src/deep_neural_network/application/
src/deep_neural_network/domain/
src/deep_neural_network/infra/
src/deep_neural_network/interfaces/
tests/
tests/conftest.py
tests/integration/
tests/integration/test_cli_sqlite_pipeline.py
tests/integration/test_fastapi_api.py
tests/unit/
tests/unit/test_architecture_boundaries.py
tests/unit/test_numpy_and_pytorch_engines.py
tests/unit/test_preprocessing_and_sampling.py
uv.lock
```

> 目录摘要已按深度 3、最多 200 项过滤生成。

## Explicit Exclusions

- `.git/`、`.venv/`、各类缓存、`Library/`、`Temp/`、`Logs/`、`logs/`、`tmp/`
- 所有 `FeedDrop/`、`NeedFiles/` 物理投喂箱及本 Manifest 自身
- 未通过 `--files` / `--from-list` 选择的业务文件
- `.env`、`.env.*`（`.env.example` 除外）、`*.key`、`*.pem` 与名称含 secret/credential 的文件

## NeedFiles Round Index
