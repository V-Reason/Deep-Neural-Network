import { ArrowRightLeft, Copy, Terminal } from "lucide-react";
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
      <div className="card" style={{ textAlign: "center", padding: "2.5rem 1.5rem" }}>
        <Terminal size={36} style={{ color: "var(--accent-numpy)", marginBottom: "0.5rem" }} />
        <h2 style={{ margin: "0 0 0.5rem", fontSize: "1.15rem" }}>
          尚未检测到双引擎配对对比实验记录
        </h2>
        <p className="card-subtitle" style={{ maxWidth: 560, margin: "0 auto 1.2rem" }}>
          请先在项目根目录执行以下 CLI 命令，在同一随机种子、同一 10–15 人样本库与 5–10
          人测试集下运行手写 NumPy 与 PyTorch 配对实验并写入 SQLite：
        </p>
        <pre
          className="mono"
          style={{
            background: "var(--bg-subtle)",
            padding: "0.8rem 1rem",
            borderRadius: "8px",
            display: "inline-block",
            border: "1px solid var(--border-strong)",
            fontSize: "0.82rem",
          }}
        >
          {CLI_COMPARE_CMD}
        </pre>
        <div style={{ marginTop: "1rem", display: "flex", justifyContent: "center", gap: "0.6rem" }}>
          <button
            type="button"
            className="btn"
            onClick={() => {
              void navigator.clipboard?.writeText(CLI_COMPARE_CMD);
              setCopied(true);
              setTimeout(() => setCopied(false), 1800);
            }}
          >
            <Copy size={14} />
            {copied ? "已复制命令" : "复制训练命令"}
          </button>
          <button type="button" className="btn btn-primary" onClick={onRefresh}>
            我已完成训练，刷新看板
          </button>
        </div>
      </div>
    );
  }

  if (!activeComparison) {
    return <div className="card">正在加载双引擎对比实验数据...</div>;
  }

  const npRun = activeComparison.runs.find((r) => r.engine === "numpy_mlp");
  const ptRun = activeComparison.runs.find((r) => r.engine === "pytorch_mlp");
  const delta = activeComparison.delta;
  const cfg = activeComparison.config_summary;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
      <div className="card">
        <div className="card-header" style={{ marginBottom: "0.75rem" }}>
          <div>
            <h2 className="card-title">
              <ArrowRightLeft size={18} style={{ color: "var(--accent-numpy)" }} />
              NumPy 纯手写浅层网络 vs PyTorch 工程版同基准对照
            </h2>
            <p className="card-subtitle">
              协议：数据源 <strong>{activeComparison.dataset_source}</strong> (
              {activeComparison.dataset_id}) · 随机种子 <strong>Seed={activeComparison.seed}</strong>{" "}
              · 样本库 <strong>{cfg.sampling.gallery_size} 人</strong> (训练{" "}
              {activeComparison.protocol.train_sample_count} 张) · 随机抽样测试{" "}
              <strong>{cfg.sampling.probe_size} 人</strong> (留出测试{" "}
              {activeComparison.protocol.probe_sample_count} 张) · 特征{" "}
              <strong>
                {cfg.feature.feature_mode.toUpperCase()} ({cfg.feature.effective_output_dim} 维)
              </strong>
            </p>
          </div>
          {groups.length > 0 && (
            <label style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
              对比实验组：{" "}
              <select
                className="select-input mono"
                value={activeComparison.comparison_group_id}
                onChange={(e) => onSelectGroup(e.target.value)}
              >
                {groups.map((g) => (
                  <option key={g.comparison_group_id} value={g.comparison_group_id}>
                    {g.comparison_group_id} ({g.dataset_source}, seed={g.seed})
                  </option>
                ))}
              </select>
            </label>
          )}
        </div>

        <div className="grid-kpi">
          <div className="kpi-card">
            <div className="kpi-label">NumPy 手写版识别率 (Probe)</div>
            <div className="kpi-value" style={{ color: "var(--accent-numpy)" }}>
              {npRun ? `${(npRun.primary_accuracy * 100).toFixed(2)}%` : "N/A"}
            </div>
            <div className="kpi-meta tabular">
              Top-3: {npRun ? `${(npRun.metrics.probe_top3_accuracy * 100).toFixed(1)}%` : "-"} ·
              Macro-F1: {npRun ? npRun.macro_f1.toFixed(4) : "-"}
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">PyTorch 工程版识别率 (Probe)</div>
            <div className="kpi-value" style={{ color: "var(--accent-pytorch)" }}>
              {ptRun ? `${(ptRun.primary_accuracy * 100).toFixed(2)}%` : "N/A"}
            </div>
            <div className="kpi-meta tabular">
              Top-3: {ptRun ? `${(ptRun.metrics.probe_top3_accuracy * 100).toFixed(1)}%` : "-"} ·
              Macro-F1: {ptRun ? ptRun.macro_f1.toFixed(4) : "-"}
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">识别率差值 Δ (PyTorch - NumPy)</div>
            <div className="kpi-value">
              {delta.probe_accuracy_diff_pytorch_minus_numpy !== null
                ? `${delta.probe_accuracy_diff_pytorch_minus_numpy >= 0 ? "+" : ""}${(
                    delta.probe_accuracy_diff_pytorch_minus_numpy * 100
                  ).toFixed(2)} pp`
                : "N/A"}
            </div>
            <div className="kpi-meta">
              同构参数量：{npRun?.parameter_count ?? "-"} vs {ptRun?.parameter_count ?? "-"} (
              {cfg.training.activation.toUpperCase()}-{cfg.training.hidden_dim},{" "}
              {cfg.training.optimizer})
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">训练耗时与加速比</div>
            <div className="kpi-value">
              {delta.train_speedup_numpy_over_pytorch !== null
                ? `${delta.train_speedup_numpy_over_pytorch.toFixed(2)}x`
                : "N/A"}
            </div>
            <div className="kpi-meta tabular">
              NumPy: {npRun ? `${npRun.train_duration_ms.toFixed(1)} ms` : "-"} · PyTorch:{" "}
              {ptRun ? `${ptRun.train_duration_ms.toFixed(1)} ms (${ptRun.device})` : "-"}
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">双引擎训练收敛曲线对比（{cfg.training.epochs} Epochs）</h3>
            <p className="card-subtitle">
              移动鼠标可精确检视任一轮次双引擎在留出 Probe 测试集与训练集上的表现
            </p>
          </div>
        </div>
        <ConvergenceChart
          seriesList={[
            ...(npRun
              ? [
                  {
                    engine: "numpy_mlp",
                    label: "NumPy 手写 MLP",
                    colorVar: "var(--accent-numpy)",
                    history: npRun.metrics.epoch_history,
                  },
                ]
              : []),
            ...(ptRun
              ? [
                  {
                    engine: "pytorch_mlp",
                    label: "PyTorch 工程 MLP",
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
            title={`NumPy 手写版混淆矩阵 (${npRun.run_id})`}
            accentVar="var(--accent-numpy)"
            matrix={npRun.metrics.confusion_matrix}
            classSubjectIds={npRun.protocol.class_subject_ids}
            probeClassIndices={npRun.protocol.probe_class_indices}
            perSubjectMetrics={npRun.metrics.per_subject_metrics}
          />
        )}
        {ptRun && (
          <ConfusionMatrixHeatmap
            title={`PyTorch 工程版混淆矩阵 (${ptRun.run_id})`}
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
