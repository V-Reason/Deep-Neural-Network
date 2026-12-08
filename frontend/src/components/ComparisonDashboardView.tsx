import { Copy, Terminal } from "lucide-react";
import { useState } from "react";
import type { ComparisonDetailDto, ComparisonSummaryDto } from "../types/api";
import { ConfusionMatrixHeatmap } from "./ConfusionMatrixHeatmap";
import { ConvergenceChart } from "./ConvergenceChart";

interface ComparisonDashboardViewProps {
  groups: ComparisonSummaryDto[];
  activeComparison: ComparisonDetailDto | null;
  loading: boolean;
  onSelectGroup: (groupId: string) => void;
  onRefresh: () => void;
}

const CLI_COMPARE_CMD =
  "uv run dnn compare --dataset-source olivetti --seed 42 --gallery-size 12 --probe-size 8";

export function ComparisonDashboardView({
  groups,
  activeComparison,
  loading,
  onSelectGroup,
  onRefresh,
}: ComparisonDashboardViewProps) {
  const [copied, setCopied] = useState(false);

  if (!loading && !activeComparison) {
    return (
      <div className="card" style={{ textAlign: "center", padding: "3rem 1.5rem" }}>
        <Terminal size={28} style={{ color: "var(--text-muted)", marginBottom: "0.6rem" }} />
        <h2 style={{ margin: "0 0 0.4rem", fontSize: "1rem", fontWeight: 600 }}>
          暂无对比实验数据
        </h2>
        <p className="card-subtitle" style={{ marginBottom: "1rem" }}>
          先在终端运行配对训练命令写入实验记录：
        </p>
        <pre
          className="mono"
          style={{
            background: "var(--bg-subtle)",
            padding: "0.7rem 1rem",
            borderRadius: "6px",
            display: "inline-block",
            border: "1px solid var(--border-subtle)",
            fontSize: "0.78rem",
            margin: "0 0 1rem",
          }}
        >
          {CLI_COMPARE_CMD}
        </pre>
        <div style={{ display: "flex", justifyContent: "center", gap: "0.5rem" }}>
          <button
            type="button"
            className="btn"
            onClick={() => {
              void navigator.clipboard?.writeText(CLI_COMPARE_CMD);
              setCopied(true);
              setTimeout(() => setCopied(false), 1800);
            }}
          >
            <Copy size={13} />
            {copied ? "已复制" : "复制命令"}
          </button>
          <button type="button" className="btn btn-primary" onClick={onRefresh}>
            刷新
          </button>
        </div>
      </div>
    );
  }

  if (!activeComparison) {
    return <div className="card meta-line">加载中...</div>;
  }

  const npRun = activeComparison.runs.find((r) => r.engine === "numpy_mlp");
  const ptRun = activeComparison.runs.find((r) => r.engine === "pytorch_mlp");
  const delta = activeComparison.delta;
  const cfg = activeComparison.config_summary;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
      <div className="page-header">
        <div>
          <h2 className="page-title">NumPy vs PyTorch</h2>
          <div className="meta-line mono" style={{ marginTop: "0.2rem" }}>
            {activeComparison.dataset_source} · seed={activeComparison.seed} · gallery{" "}
            {cfg.sampling.gallery_size} ({activeComparison.protocol.train_sample_count}) / probe{" "}
            {cfg.sampling.probe_size} ({activeComparison.protocol.probe_sample_count}) ·{" "}
            {cfg.feature.feature_mode.toUpperCase()} {cfg.feature.effective_output_dim}d
          </div>
        </div>
        {groups.length > 0 && (
          <select
            className="select-input mono"
            aria-label="选择对比实验组"
            value={activeComparison.comparison_group_id}
            onChange={(e) => onSelectGroup(e.target.value)}
          >
            {groups.map((g) => (
              <option key={g.comparison_group_id} value={g.comparison_group_id}>
                {g.comparison_group_id} ({g.dataset_source}, seed={g.seed})
              </option>
            ))}
          </select>
        )}
      </div>

      <div className="grid-kpi">
        <div className="kpi-card">
          <div className="kpi-label">
            <span className="dot" style={{ background: "var(--accent-numpy)" }} />
            NumPy 识别率
          </div>
          <div className="kpi-value">
            {npRun ? `${(npRun.primary_accuracy * 100).toFixed(2)}%` : "—"}
          </div>
          <div className="kpi-meta tabular">
            Top-3 {npRun ? `${(npRun.metrics.probe_top3_accuracy * 100).toFixed(1)}%` : "—"} · F1{" "}
            {npRun ? npRun.macro_f1.toFixed(4) : "—"}
          </div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">
            <span className="dot" style={{ background: "var(--accent-pytorch)" }} />
            PyTorch 识别率
          </div>
          <div className="kpi-value">
            {ptRun ? `${(ptRun.primary_accuracy * 100).toFixed(2)}%` : "—"}
          </div>
          <div className="kpi-meta tabular">
            Top-3 {ptRun ? `${(ptRun.metrics.probe_top3_accuracy * 100).toFixed(1)}%` : "—"} · F1{" "}
            {ptRun ? ptRun.macro_f1.toFixed(4) : "—"}
          </div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">差值 Δ</div>
          <div className="kpi-value">
            {delta.probe_accuracy_diff_pytorch_minus_numpy !== null
              ? `${delta.probe_accuracy_diff_pytorch_minus_numpy >= 0 ? "+" : ""}${(
                  delta.probe_accuracy_diff_pytorch_minus_numpy * 100
                ).toFixed(2)} pp`
              : "—"}
          </div>
          <div className="kpi-meta mono">
            {npRun?.parameter_count ?? "—"} params · {cfg.training.activation}-
            {cfg.training.hidden_dim}
          </div>
        </div>

        <div className="kpi-card">
          <div className="kpi-label">训练耗时</div>
          <div className="kpi-value">
            {delta.train_speedup_numpy_over_pytorch !== null
              ? `${delta.train_speedup_numpy_over_pytorch.toFixed(2)}x`
              : "—"}
          </div>
          <div className="kpi-meta tabular">
            {npRun ? `${npRun.train_duration_ms.toFixed(1)} ms` : "—"} /{" "}
            {ptRun ? `${ptRun.train_duration_ms.toFixed(1)} ms` : "—"}
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h3 className="card-title">收敛曲线</h3>
          <span className="meta-line mono">{cfg.training.epochs} epochs</span>
        </div>
        <ConvergenceChart
          seriesList={[
            ...(npRun
              ? [
                  {
                    engine: "numpy_mlp",
                    label: "NumPy",
                    colorVar: "var(--accent-numpy)",
                    history: npRun.metrics.epoch_history,
                  },
                ]
              : []),
            ...(ptRun
              ? [
                  {
                    engine: "pytorch_mlp",
                    label: "PyTorch",
                    colorVar: "var(--accent-pytorch)",
                    history: ptRun.metrics.epoch_history,
                  },
                ]
              : []),
          ]}
        />
      </div>

      <div className="grid-2col">
        {npRun && (
          <ConfusionMatrixHeatmap
            title="NumPy 混淆矩阵"
            subtitle={npRun.run_id}
            accentVar="var(--accent-numpy)"
            matrix={npRun.metrics.confusion_matrix}
            classSubjectIds={npRun.protocol.class_subject_ids}
            probeClassIndices={npRun.protocol.probe_class_indices}
            perSubjectMetrics={npRun.metrics.per_subject_metrics}
          />
        )}
        {ptRun && (
          <ConfusionMatrixHeatmap
            title="PyTorch 混淆矩阵"
            subtitle={ptRun.run_id}
            accentVar="var(--accent-pytorch)"
            matrix={ptRun.metrics.confusion_matrix}
            classSubjectIds={ptRun.protocol.class_subject_ids}
            probeClassIndices={ptRun.protocol.probe_class_indices}
            perSubjectMetrics={ptRun.metrics.per_subject_metrics}
          />
        )}
      </div>
    </div>
  );
}
