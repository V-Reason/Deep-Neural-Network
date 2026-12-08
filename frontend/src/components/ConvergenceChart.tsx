import { useState } from "react";
import type { EpochMetricDto } from "../types/api";

export interface ConvergenceSeries {
  engine: string;
  label: string;
  colorVar: string;
  history: EpochMetricDto[];
}

interface ConvergenceChartProps {
  seriesList: ConvergenceSeries[];
}

type ChartMetricMode = "accuracy" | "loss";

export function ConvergenceChart({ seriesList }: ConvergenceChartProps) {
  const [mode, setMode] = useState<ChartMetricMode>("accuracy");
  const [hoverEpoch, setHoverEpoch] = useState<number | null>(null);

  const nonEmpty = seriesList.filter((s) => s.history.length > 0);
  if (nonEmpty.length === 0) {
    return <p className="card-subtitle">暂无 Epoch 收敛轨迹记录。</p>;
  }

  const width = 680;
  const height = 280;
  const padLeft = 52;
  const padRight = 20;
  const padTop = 18;
  const padBottom = 34;
  const plotW = width - padLeft - padRight;
  const plotH = height - padTop - padBottom;

  const maxEpoch = Math.max(
    1,
    ...nonEmpty.flatMap((s) => s.history.map((pt) => pt.epoch)),
  );

  const allValues = nonEmpty.flatMap((s) =>
    s.history.flatMap((pt) =>
      mode === "accuracy"
        ? [pt.train_accuracy, pt.eval_accuracy]
        : [pt.train_loss, pt.eval_loss],
    ),
  );
  const yMin = 0;
  const rawMax = Math.max(...allValues, mode === "accuracy" ? 1 : 0.1);
  const yMax = mode === "accuracy" ? 1.0 : rawMax * 1.08;

  const toX = (epoch: number) =>
    padLeft + ((epoch - 1) / Math.max(1, maxEpoch - 1)) * plotW;
  const toY = (val: number) =>
    padTop + plotH - ((val - yMin) / Math.max(1e-9, yMax - yMin)) * plotH;

  const buildPath = (pts: Array<{ x: number; y: number }>): string =>
    pts
      .map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`)
      .join(" ");

  const activeEpoch = hoverEpoch ?? maxEpoch;

  return (
    <div>
      <div className="card-header" style={{ marginBottom: "0.65rem" }}>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", fontSize: "0.78rem" }}>
          {nonEmpty.map((s) => {
            const pt =
              s.history.find((h) => h.epoch === activeEpoch) ??
              s.history[s.history.length - 1];
            const evalVal =
              mode === "accuracy"
                ? `${(pt.eval_accuracy * 100).toFixed(1)}%`
                : pt.eval_loss.toFixed(4);
            const trainVal =
              mode === "accuracy"
                ? `${(pt.train_accuracy * 100).toFixed(1)}%`
                : pt.train_loss.toFixed(4);
            return (
              <span key={s.engine} className="badge tabular" style={{ borderColor: s.colorVar }}>
                <strong style={{ color: s.colorVar }}>{s.label}</strong>
                <span>Epoch {pt.epoch}:</span>
                <span>Probe={evalVal}</span>
                <span style={{ color: "var(--text-muted)" }}>(Train={trainVal})</span>
              </span>
            );
          })}
        </div>
        <div style={{ display: "flex", gap: "0.35rem" }}>
          <button
            type="button"
            className={`btn ${mode === "accuracy" ? "btn-primary" : ""}`}
            onClick={() => setMode("accuracy")}
          >
            识别率曲线 Accuracy
          </button>
          <button
            type="button"
            className={`btn ${mode === "loss" ? "btn-primary" : ""}`}
            onClick={() => setMode("loss")}
          >
            损失曲线 Loss
          </button>
        </div>
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        style={{ width: "100%", height: "auto", display: "block" }}
        role="img"
        aria-label={`Epoch ${mode} convergence chart`}
        onMouseMove={(e) => {
          const rect = e.currentTarget.getBoundingClientRect();
          const relX = ((e.clientX - rect.left) / rect.width) * width - padLeft;
          const ratio = Math.min(1, Math.max(0, relX / plotW));
          setHoverEpoch(Math.max(1, Math.round(1 + ratio * (maxEpoch - 1))));
        }}
        onMouseLeave={() => setHoverEpoch(null)}
      >
        {[0, 0.25, 0.5, 0.75, 1].map((tick) => {
          const val = yMin + tick * (yMax - yMin);
          const y = toY(val);
          const label =
            mode === "accuracy" ? `${Math.round(val * 100)}%` : val.toFixed(2);
          return (
            <g key={tick}>
              <line
                x1={padLeft}
                y1={y}
                x2={width - padRight}
                y2={y}
                stroke="var(--chart-grid)"
                strokeDasharray="3 3"
              />
              <text
                x={padLeft - 8}
                y={y + 4}
                textAnchor="end"
                fontSize="11"
                fill="var(--text-secondary)"
              >
                {label}
              </text>
            </g>
          );
        })}

        {nonEmpty.map((s) => {
          const evalPts = s.history.map((pt) => ({
            x: toX(pt.epoch),
            y: toY(mode === "accuracy" ? pt.eval_accuracy : pt.eval_loss),
          }));
          const trainPts = s.history.map((pt) => ({
            x: toX(pt.epoch),
            y: toY(mode === "accuracy" ? pt.train_accuracy : pt.train_loss),
          }));
          return (
            <g key={s.engine}>
              <path
                d={buildPath(trainPts)}
                fill="none"
                stroke={s.colorVar}
                strokeWidth="1.4"
                strokeDasharray="4 4"
                opacity="0.55"
              />
              <path
                d={buildPath(evalPts)}
                fill="none"
                stroke={s.colorVar}
                strokeWidth="2.4"
              />
            </g>
          );
        })}

        {hoverEpoch !== null && (
          <line
            x1={toX(hoverEpoch)}
            y1={padTop}
            x2={toX(hoverEpoch)}
            y2={padTop + plotH}
            stroke="var(--text-secondary)"
            strokeWidth="1"
            strokeDasharray="2 2"
          />
        )}

        <text
          x={padLeft + plotW / 2}
          y={height - 6}
          textAnchor="middle"
          fontSize="11"
          fill="var(--text-secondary)"
        >
          训练轮次 Epoch (1 – {maxEpoch}，实线: Probe 留出测试集 / 虚线: 训练集)
        </text>
      </svg>
    </div>
  );
}
