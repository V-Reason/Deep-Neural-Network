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
    return <p className="card-subtitle">暂无轨迹数据。</p>;
  }

  const width = 680;
  const height = 250;
  const padLeft = 46;
  const padRight = 16;
  const padTop = 14;
  const padBottom = 28;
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
      <div className="card-header" style={{ marginBottom: "0.75rem" }}>
        <div style={{ display: "flex", gap: "1.1rem", flexWrap: "wrap", fontSize: "0.78rem" }}>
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
              <div
                key={s.engine}
                className="tabular"
                style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}
              >
                <span className="dot" style={{ background: s.colorVar }} />
                <span style={{ fontWeight: 600 }}>{s.label}</span>
                <span className="mono" style={{ color: "var(--text-secondary)" }}>
                  E{pt.epoch} · {evalVal}
                </span>
                <span className="mono" style={{ color: "var(--text-muted)" }}>
                  ({trainVal})
                </span>
              </div>
            );
          })}
        </div>
        <div className="segmented">
          <button
            type="button"
            className={`segmented-btn ${mode === "accuracy" ? "active" : ""}`}
            onClick={() => setMode("accuracy")}
          >
            准确率
          </button>
          <button
            type="button"
            className={`segmented-btn ${mode === "loss" ? "active" : ""}`}
            onClick={() => setMode("loss")}
          >
            损失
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
              />
              <text
                x={padLeft - 8}
                y={y + 4}
                textAnchor="end"
                fontSize="10.5"
                fill="var(--text-muted)"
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
                strokeWidth="1.25"
                strokeDasharray="3 3"
                opacity="0.4"
              />
              <path
                d={buildPath(evalPts)}
                fill="none"
                stroke={s.colorVar}
                strokeWidth="2"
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
            stroke="var(--border-strong)"
            strokeWidth="1"
          />
        )}

        <text
          x={padLeft}
          y={height - 6}
          textAnchor="start"
          fontSize="10.5"
          fill="var(--text-muted)"
        >
          1
        </text>
        <text
          x={padLeft + plotW / 2}
          y={height - 6}
          textAnchor="middle"
          fontSize="10.5"
          fill="var(--text-muted)"
        >
          实线 Probe · 虚线 Train
        </text>
        <text
          x={width - padRight}
          y={height - 6}
          textAnchor="end"
          fontSize="10.5"
          fill="var(--text-muted)"
        >
          {maxEpoch}
        </text>
      </svg>
    </div>
  );
}
