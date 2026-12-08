import { ArrowRight } from "lucide-react";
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
      <div className="page-header">
        <h2 className="page-title">系统概览</h2>
        {health && (
          <span className="meta-line mono">
            {health.service} v{health.version}
          </span>
        )}
      </div>

      <div className="grid-kpi">
        <div className="kpi-card">
          <div className="kpi-label">服务状态</div>
          <div
            className="kpi-value"
            style={{
              color: health?.database_connected ? "var(--status-ok)" : "var(--status-err)",
            }}
          >
            {health ? (health.database_connected ? "ONLINE" : "DEGRADED") : "OFFLINE"}
          </div>
          <div className="kpi-meta">SQLite WAL</div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">当前阶段</div>
          <div className="kpi-value mono">Phase {health?.active_phase ?? 1}</div>
          <div className="kpi-meta">浅层人脸双引擎对照</div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">运行记录</div>
          <div className="kpi-value mono">{health?.total_runs ?? 0}</div>
          <div className="kpi-meta">Runs</div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">对比实验组</div>
          <div className="kpi-value mono">{health?.total_comparison_groups ?? 0}</div>
          <div className="kpi-meta mono">
            {health ? health.timestamp_utc.slice(0, 19).replace("T", " ") + " UTC" : "—"}
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h3 className="card-title">任务注册表</h3>
        </div>

        {tasks.length === 0 ? (
          <p className="card-subtitle">暂无任务信息。</p>
        ) : (
          <div className="grid-2col">
            {tasks.map((task) => {
              const isActive = task.status === "ACTIVE";
              return (
                <div
                  key={task.task_id}
                  style={{
                    border: "1px solid var(--border-subtle)",
                    borderRadius: "6px",
                    padding: "1rem 1.1rem",
                    display: "flex",
                    flexDirection: "column",
                    gap: "0.65rem",
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      gap: "0.5rem",
                    }}
                  >
                    <span className="mono" style={{ fontWeight: 600, fontSize: "0.86rem" }}>
                      {task.task_id}
                    </span>
                    <span className={`badge ${isActive ? "badge-ok" : "badge-planned"}`}>
                      {isActive ? "ACTIVE · Phase 1" : `PLANNED · Phase ${task.phase}`}
                    </span>
                  </div>

                  <div style={{ fontWeight: 600, fontSize: "0.9rem" }}>{task.title}</div>

                  <div
                    className="mono meta-line"
                    style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem" }}
                  >
                    <span>
                      {task.input_shape.channels}×{task.input_shape.height}×{task.input_shape.width}
                    </span>
                    <span>{task.supported_engines.join(" / ")}</span>
                    <span>{task.run_count} runs</span>
                  </div>

                  {isActive ? (
                    <div style={{ display: "flex", gap: "0.5rem", marginTop: "0.35rem" }}>
                      <button
                        type="button"
                        className="btn btn-primary"
                        onClick={() => onNavigate("comparison")}
                      >
                        对照看板
                        <ArrowRight size={13} />
                      </button>
                      <button
                        type="button"
                        className="btn"
                        onClick={() => onNavigate("playground")}
                      >
                        实时推理
                        <ArrowRight size={13} />
                      </button>
                    </div>
                  ) : (
                    <div className="meta-line" style={{ marginTop: "0.35rem" }}>
                      Phase 2 扩展预留
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
