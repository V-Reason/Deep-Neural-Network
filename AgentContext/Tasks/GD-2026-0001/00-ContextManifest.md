# 00-ContextManifest — GD-2026-0001

- Workflow Version: v4.0
- Project Profile: core@4.0.0 + generic@4.0.0
- Profile Hash: sha256:80314efca100a72c6c6dd66311575d3496de3c06c11dd5cf847ac048b2fd5a86
- Task ID: GD-2026-0001
- Base Commit: bb13acf407ee40428f1ccbd3c9db70273f0be1b5
- Baseline Generated At: 2026-12-08T11:23:51+08:00
- Baseline Generation Mode: baseline
- Chat Safe: ON
- Budget Limit: 150000
- Need Files Rounds: 0

## Token Budget

| 层级 | 估算 Token | 预算/状态 |
| --- | ---: | --- |
| L1 | 270 | 不在 4,096–8,000 隐式缓存甜点区 |
| L2 | 344 | 模块层建议 ≤ 30,000 |
| L3 | 600 | 代码层建议 ≤ 100,000 |
| Total | 1214 | 未超过 150000 |

> Token 为启发式估算：每个 CJK 字符计 1，其余非空白字符合计 ÷ 4 后向上取整。

## File Mapping

| 暂存名 | 层级 | 原路径 | 估算 Token | SHA-256 |
| --- | --- | --- | ---: | --- |
| `L1-ProjectOverview.md` | L1 | `AgentContext/ProjectOverview.md` | 110 | f44cda5850785216edc1aa4f8df011d8bb3c72382d62f7dc9211e9033b638a84 |
| `L1-CodingStandards.md` | L1 | `AgentContext/CodingStandards.md` | 71 | c801b44337a7e19f9ba32fb1bab2362748f49d060b517bbbea78f480e8d7de79 |
| `L1-BuildAndTest.md` | L1 | `AgentContext/BuildAndTest.md` | 89 | d0ac667a8ba75a7c5cfc3fb223f2cf6a2d75d7f4c66d1d95e1959a62e1fab465 |
| `L2-ProjectBoard.md` | L2 | `AgentContext/ProjectBoard.md` | 181 | a4dee73666e6eb628134a9bc4eeeb5765049fb6a2a2a0ac84b8213314d7fa07a |
| `L2-Architecture.md` | L2 | `AgentContext/Architecture.md` | 71 | 617b4a1cf0068ad8c2bda5697c2e5c8ec7a538a20bf2ea1f6a708e3f50cc16f4 |
| `L2-ModuleMap.md` | L2 | `AgentContext/ModuleMap.md` | 41 | 017180bd40b7bce14da7321b218ba4d08ad816a2f60bb457e47e5493348afdf5 |
| `L2-Dependencies.md` | L2 | `AgentContext/Dependencies.md` | 51 | 5252ffc8ca374a6c35611ff03bd442e1bb52aa79f2e7f9faa2846ad5d528c261 |
| `L3-git-recent-context.txt` | L3 | `git:recent` | 600 | 1f0b74a68f01b5b47f954eb595953b0fabd3cbb418436574bdefe055323eb1d9 |

## Project Tree Summary

```text
.gitattributes
.gitignore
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
AgentContext/Tasks/Templates/
AgentContext/WorkflowLock.toml
AgentContext/WorkflowProfile.toml
LICENSE
README.md
docs/
docs/assignments/
docs/assignments/assgts_1.md
docs/assignments/assgts_2.md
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
```

> 目录摘要已按深度 3、最多 200 项过滤生成。

## Explicit Exclusions

- `.git/`、`.venv/`、各类缓存、`Library/`、`Temp/`、`Logs/`、`logs/`、`tmp/`
- 所有 `FeedDrop/`、`NeedFiles/` 物理投喂箱及本 Manifest 自身
- 未通过 `--files` / `--from-list` 选择的业务文件
- `.env`、`.env.*`（`.env.example` 除外）、`*.key`、`*.pem` 与名称含 secret/credential 的文件

## NeedFiles Round Index
