# 00-ContextManifest — GD-2026-0002

- Workflow Version: v4.0
- Project Profile: core@4.0.0 + generic@4.0.0
- Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
- Task ID: GD-2026-0002
- Base Commit: 9100850d5ef2c7b034cb3a88e66cae4f3d0f0d34
- Baseline Generated At: 2026-12-08T12:27:58+08:00
- Baseline Generation Mode: baseline
- Chat Safe: ON
- Budget Limit: 150000
- Need Files Rounds: 0

## Token Budget

| 层级 | 估算 Token | 预算/状态 |
| --- | ---: | --- |
| L1 | 798 | 不在 4,096–8,000 隐式缓存甜点区 |
| L2 | 1835 | 模块层建议 ≤ 30,000 |
| L3 | 1156 | 代码层建议 ≤ 100,000 |
| Total | 3789 | 未超过 150000 |

> Token 为启发式估算：每个 CJK 字符计 1，其余非空白字符合计 ÷ 4 后向上取整。

## File Mapping

| 暂存名 | 层级 | 原路径 | 估算 Token | SHA-256 |
| --- | --- | --- | ---: | --- |
| `L1-ProjectOverview.md` | L1 | `AgentContext/ProjectOverview.md` | 455 | bca1a41572901b39a77ade431c1a2027c0cf4c00d1fb774c8cf3fea3fd71761a |
| `L1-CodingStandards.md` | L1 | `AgentContext/CodingStandards.md` | 71 | c801b44337a7e19f9ba32fb1bab2362748f49d060b517bbbea78f480e8d7de79 |
| `L1-BuildAndTest.md` | L1 | `AgentContext/BuildAndTest.md` | 272 | 3f06c0bfb3c2cbc95e4e1ac59e210cbdb36c6748a780e5612aabe33edd13d33d |
| `L2-ProjectBoard.md` | L2 | `AgentContext/ProjectBoard.md` | 221 | a35bf4245fa42ef90d6f3ca415656e69d7e30f9f43dbbbb3d32f354b0bbe2cca |
| `L2-Architecture.md` | L2 | `AgentContext/Architecture.md` | 551 | cd2560c67c47dfcbb2db44674d9cf62aa5fa190930cef11c2aed19bf6006e287 |
| `L2-ModuleMap.md` | L2 | `AgentContext/ModuleMap.md` | 768 | 5906f90a2a9223600f0d8eb30b62e265d1cbc3a1c1ef9f2e9c5a3a4c5668309d |
| `L2-Dependencies.md` | L2 | `AgentContext/Dependencies.md` | 295 | 36c50401a7cdc5d0b99b2c4551805356472bd9fd53b21614585ebb98957904d9 |
| `L3-git-recent-context.txt` | L3 | `git:recent` | 1156 | f4c44341bca569bf9b2514db106cafb45be3f33015b3c003e43cf0f5439a8797 |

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
