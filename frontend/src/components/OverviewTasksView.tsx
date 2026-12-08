import { Activity, ArrowRight, Cpu, Layers, Shield, Sigma } from "lucide-react";
import type { ActiveTab } from "../App";
import type { HealthResponseDto, TaskSpecDto } from "../types/api";

interface OverviewTasksViewProps {
  health: HealthResponseDto | null;
  tasks: TaskSpecDto[];
  onNavigate: (tab: ActiveTab) => void;
}

export function OverviewTasksView({
  health,
  tasks,
  onNavigate,
}: OverviewTasksViewProps) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
      <div className="card">
        <div className="card-header">
          <div>
            <h2 className="card-title">
              <Activity size={18} style={{ color: "var(--status-ok)" }} />
              系统运行健康与存储脉搏（Health &amp; Phase Status）
            </h2>
            <p className="card-subtitle">
              实时同步 FastAPI `/api/v1/health` 与 SQLite WAL 持久化仓储状态
            </p>
          </div>
          {health && (
            <span className="badge badge-ok mono">
              {health.service} v{health.version}
            </span>
          )}
        </div>

        <div className="grid-kpi">
          <div className="kpi-card">
            <div className="kpi-label">服务在线状态</div>
            <div
              className="kpi-value"
              style={{
                color: health?.database_connected ? "var(--status-ok)" : "var(--status-err)",
              }}
            >
              {health ? (health.database_connected ? "ONLINE" : "DEGRADED") : "OFFLINE"}
            </div>
            <div className="kpi-meta">SQLite WAL + foreign_keys=ON</div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">当前激活阶段</div>
            <div className="kpi-value mono">Phase {health?.active_phase ?? 1}</div>
            <div className="kpi-meta">浅层人脸识别与双引擎对照</div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">累计实验运行数</div>
            <div className="kpi-value mono">{health?.total_runs ?? 0}</div>
            <div className="kpi-meta">含 NumPy 手写版与 PyTorch 工程版</div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">累计配对对比组</div>
            <div className="kpi-value mono">{health?.total_comparison_groups ?? 0}</div>
            <div className="kpi-meta mono">
              {health ? health.timestamp_utc.slice(0, 19).replace("T", " ") + " UTC" : "-"}
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <div>
            <h2 className="card-title">
              <Layers size={18} style={{ color: "var(--accent-numpy)" }} />
              双阶段任务注册表与扩展槽（Task Registry &amp; Phase 2 Slot）
            </h2>
            <p className="card-subtitle">
              统一框架同时管理 Phase 1 激活任务与 Phase 2 预留扩展槽（动态来自 `/api/v1/tasks`）
            </p>
          </div>
        </div>

        {tasks.length === 0 ? (
          <p className="card-subtitle">暂未获取到后端任务注册信息。</p>
        ) : (
          <div className="grid-2col">
            {tasks.map((task) => {
              const isActive = task.status === "ACTIVE";
              return (
                <div
                  key={task.task_id}
                  style={{
                    border: "1px solid var(--border-subtle)",
                    borderRadius: "10px",
                    padding: "1rem 1.15rem",
                    background: "var(--bg-subtle)",
                    display: "flex",
                    flexDirection: "column",
                    gap: "0.75rem",
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      gap: "0.5rem",
                      flexWrap: "wrap",
                    }}
                  >
                    <span className="mono" style={{ fontWeight: 700, fontSize: "0.95rem" }}>
                      {task.task_id}
                    </span>
                    <span className={`badge ${isActive ? "badge-ok" : "badge-planned"}`}>
                      {isActive ? "ACTIVE · Phase 1" : `PLANNED · Phase ${task.phase} 扩展槽`}
                    </span>
                  </div>

                  <div>
                    <div style={{ fontWeight: 700, fontSize: "0.96rem" }}>{task.title}</div>
                    <p className="card-subtitle" style={{ marginTop: "0.3rem" }}>
                      {task.description}
                    </p>
                  </div>

                  <div
                    className="mono"
                    style={{
                      display: "flex",
                      flexWrap: "wrap",
                      gap: "0.5rem",
                      fontSize: "0.75rem",
                      color: "var(--text-secondary)",
                    }}
                  >
                    <span className="badge">
                      输入张量 {task.input_shape.channels}×{task.input_shape.height}×
                      {task.input_shape.width}
                    </span>
                    <span className="badge">
                      支持引擎: {task.supported_engines.join(" / ")}
                    </span>
                    <span className="badge">累计运行: {task.run_count}</span>
                  </div>

                  {isActive ? (
                    <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", marginTop: "auto" }}>
                      <button
                        type="button"
                        className="btn btn-primary"
                        onClick={() => onNavigate("comparison")}
                      >
                        前往双引擎看板
                        <ArrowRight size={14} />
                      </button>
                      <button
                        type="button"
                        className="btn"
                        onClick={() => onNavigate("playground")}
                      >
                        前往推理实验室
                        <ArrowRight size={14} />
                      </button>
                    </div>
                  ) : (
                    <div
                      className="card-subtitle"
                      style={{
                        marginTop: "auto",
                        paddingTop: "0.5rem",
                        borderTop: "1px dashed var(--border-subtle)",
                      }}
                    >
                      Phase 2 路线图：复用核心仓储、实验对比与单图推理协议，接入动物 / 汽车 /
                      建筑物深层视觉网络与基线对照实验。
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      <div className="grid-2col">
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Cpu size={17} style={{ color: "var(--accent-numpy)" }} />
              严格四层单向洁净架构
            </h3>
          </div>
          <pre
            className="mono"
            style={{
              margin: 0,
              padding: "0.9rem 1rem",
              borderRadius: "9px",
              background: "var(--bg-subtle)",
              border: "1px solid var(--border-subtle)",
              fontSize: "0.78rem",
              overflowX: "auto",
            }}
          >{`interfaces (CLI ` + "`dnn`" + ` / FastAPI ` + "`/api/v1/*`" + ` / Container)
    ├──▶ application (sampling, experiment, inference)
    │        └──▶ domain (models, ports, SVD-PCA, NumPy MLP)
    └──▶ infra (engines, datasets, artifact_store, sqlite_repo)`}</pre>
          <p className="card-subtitle" style={{ marginTop: "0.75rem" }}>
            `domain/` 仅依赖 Python 标准库与 NumPy；`application/` 不得导入 `infra/` 或
            `interfaces/`；所有边界均受 AST 静态单元测试强制约束。
          </p>
        </div>

        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <Sigma size={17} style={{ color: "var(--accent-pytorch)" }} />
              作业 1 核心算法与安全不变量
            </h3>
          </div>
          <ul
            style={{
              margin: 0,
              paddingLeft: "1.15rem",
              display: "flex",
              flexDirection: "column",
              gap: "0.55rem",
              fontSize: "0.82rem",
              color: "var(--text-secondary)",
            }}
          >
            <li>
              <strong style={{ color: "var(--text-primary)" }}>零数据泄漏特征工程：</strong>
              仅在训练集拟合 Z-score 统计量与确定性符号对齐 SVD-PCA 主成分，杜绝测试集信息渗漏。
            </li>
            <li>
              <strong style={{ color: "var(--text-primary)" }}>纯手写反向传播数值精度：</strong>
              手动推导交叉熵 + L2 正则解析梯度（支持 Adam / SGD+Momentum），通过有限差分数值梯度检验（相对误差{" "}
              <span className="mono">&lt; 1e-6</span>）。
            </li>
            <li>
              <strong style={{ color: "var(--text-primary)" }}>安全序列化与 SHA-256 校验：</strong>
              NumPy 使用 <span className="mono">.npz (allow_pickle=False)</span>，PyTorch 使用{" "}
              <span className="mono">.pt (weights_only=True)</span>，推理前实时校验产物聚合 SHA-256。
            </li>
          </ul>
          <div
            style={{
              marginTop: "0.85rem",
              display: "flex",
              alignItems: "center",
              gap: "0.4rem",
              fontSize: "0.78rem",
              color: "var(--status-ok)",
            }}
          >
            <Shield size={14} />
            前后端通过强类型 OpenAPI `/api/v1/*` 契约与统一错误信封解耦协作
          </div>
        </div>
      </div>
    </div>
  );
}
