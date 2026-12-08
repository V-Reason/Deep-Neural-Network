# Role-Model Policy — Deep-Neural-Network

> 本文件固定本项目 Agent Workflow v4.0 各角色对应的运行模式与模型配置。  
> 运行模式：**全部 Agent 模式，Antigravity 桌面端各自独立会话**。

## 角色与模型矩阵

| 角色 | 技能入口 | 绑定模型 | 思考档位 (Effort) | 调整策略与说明 |
| --- | --- | --- | --- | --- |
| **Planner** | `planner-orchestrator` | **Gemini 4 Carbon** | `high` 或 `medium` | 根据任务复杂度（架构规划 / 常规迭代）动态调整 |
| **Secretary** | `secretary-router` | **Gemini 4 Neon** | `medium` 或 `high` | 常规调度与澄清用 `medium`，复杂复盘或提案用 `high` |
| **Worker** | `worker-engine` | **Gemini 4 Hydrogen** | `medium` 或 `high` | 常规模块施工用 `medium`，复杂算法/核心框架用 `high` |
| **Watchdog** | `watchdog-inspector` | **Gemini 4 Hydrogen** | `medium` 或 `low` | L1/L2 门禁实跑与审计用 `medium`，轻量复核用 `low` |

## 执行纪律

1. **会话隔离**：Planner、Secretary、Worker、Watchdog 均在 Antigravity 桌面端使用独立会话运行，严禁在同一会话内混跑施工与验收。
2. **权责一致**：角色边界严格遵循 `AGENTS.md` 与 `.agents/skills/` 对应角色文档；模型档位调整仅影响推理深度，不改变角色写权限。
3. **变更生效**：如需更换角色绑定模型，须由 CEO 拍板后更新本文件。
