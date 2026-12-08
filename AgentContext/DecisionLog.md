# DecisionLog — Deep-Neural-Network

| ADR | 日期 | 决策 | 理由 | 替代方案 | 状态 |
| --- | --- | --- | --- | --- | --- |
| ADR-001 | 2026-12-08 | Phase 1 采用三棒拓扑拆分：`GD-2026-0001`（核心底座+CLI）-> `GD-2026-0002`（FastAPI 后端）-> `GD-2026-0003`（React/Vite 前端） | 隔离写入边界、控制单次施工与验收复杂度、降低前后端联调返工风险 | 单期全量一次性施工 | ACCEPTED |
| ADR-002 | 2026-12-08 | CLI 训评入库（SQLite WAL）+ Web 高质感展示与单图实时推理 | 避免重型异步训练队列与 WebSocket 状态管理复杂度，兼顾作品集展示质感 | 前端直接触发后台训练与在线样本标注 | ACCEPTED |
| ADR-003 | 2026-12-08 | 作业 1 落地 NumPy 纯手写浅层网络 + PyTorch 同构工程版双实现对照，并以 Olivetti Faces + 本地 `directory` 为双模数据源 | 兼顾底层反向传播学术深度与工程框架展示，且支持无外网离线复现 | 单一 PyTorch 实现或依赖外网 LFW | ACCEPTED |
| ADR-004 | 2026-12-08 | 强制安全序列化（`np.load(..., allow_pickle=False)`、`torch.load(..., weights_only=True)`）与产物聚合 SHA-256 校验 | 彻底消除 Pickle 反序列化安全风险并保障推理产物完整性 | `pickle` / `joblib` 持久化 | ACCEPTED |
| ADR-005 | 2026-12-08 | Phase 1B 暴露 9 条只读 `GET` + 1 条无状态 `POST /api/v1/infer` 路由，统一 `ErrorResponseDto` 错误信封并直接复用 `SqliteExperimentRepository` 与 `container.py` | 零重型 ORM、零写库副作用、OpenAPI 3.1 强类型契约支撑 Phase 1C 前端零返工接入 | 引入 SQLAlchemy 或前端触发异步训练 | ACCEPTED |
