import { useState } from "react";
import type { SubjectMetricDto } from "../types/api";

interface ConfusionMatrixHeatmapProps {
  title: string;
  subtitle?: string;
  accentVar: string;
  matrix: number[][];
  classSubjectIds: string[];
  probeClassIndices: number[];
  perSubjectMetrics: SubjectMetricDto[];
}

export function ConfusionMatrixHeatmap({
  title,
  subtitle,
  accentVar,
  matrix,
  classSubjectIds,
  probeClassIndices,
  perSubjectMetrics,
}: ConfusionMatrixHeatmapProps) {
  const [selectedCell, setSelectedCell] = useState<{ row: number; col: number } | null>(
    null,
  );
  const probeSet = new Set(probeClassIndices);
  const maxCount = Math.max(1, ...matrix.flat());

  return (
    <div className="card">
      <div className="card-header">
        <div>
          <h3 className="card-title">
            <span className="dot" style={{ background: accentVar }} />
            {title}
          </h3>
        </div>
        <span className="meta-line mono">
          {subtitle ? `${subtitle} · ` : ""}★ Probe
        </span>
      </div>

      <div style={{ overflowX: "auto" }}>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: `68px repeat(${classSubjectIds.length}, minmax(26px, 1fr))`,
            gap: "2px",
            fontSize: "0.7rem",
            alignItems: "center",
          }}
        >
          <div />
          {classSubjectIds.map((subj, colIdx) => (
            <div
              key={subj}
              className="mono"
              style={{
                textAlign: "center",
                color: probeSet.has(colIdx) ? "var(--text-primary)" : "var(--text-muted)",
                fontSize: "0.65rem",
                overflow: "hidden",
                textOverflow: "ellipsis",
              }}
              title={subj}
            >
              {subj.replace("olivetti_", "s")}
            </div>
          ))}

          {matrix.map((rowVals, rowIdx) => {
            const subj = classSubjectIds[rowIdx] ?? `c${rowIdx}`;
            const isProbe = probeSet.has(rowIdx);
            return (
              <div key={`row-${subj}`} style={{ display: "contents" }}>
                <div
                  className="mono"
                  style={{
                    fontSize: "0.68rem",
                    color: isProbe ? "var(--text-primary)" : "var(--text-muted)",
                    fontWeight: isProbe ? 600 : 400,
                    paddingRight: "4px",
                    whiteSpace: "nowrap",
                  }}
                  title={subj}
                >
                  {isProbe ? "★ " : "  "}
                  {subj.replace("olivetti_", "s")}
                </div>
                {rowVals.map((count, colIdx) => {
                  const isDiag = rowIdx === colIdx;
                  const intensity = count > 0 ? 0.1 + 0.32 * (count / maxCount) : 0;
                  const bg =
                    count === 0
                      ? "var(--bg-subtle)"
                      : isDiag
                        ? `rgba(var(--heatmap-ok-rgb), ${intensity.toFixed(2)})`
                        : `rgba(var(--heatmap-err-rgb), ${intensity.toFixed(2)})`;
                  return (
                    <button
                      key={`cell-${rowIdx}-${colIdx}`}
                      type="button"
                      className="mono"
                      onClick={() => setSelectedCell({ row: rowIdx, col: colIdx })}
                      style={{
                        aspectRatio: "1 / 1",
                        border: "1px solid var(--border-subtle)",
                        borderRadius: "3px",
                        background: bg,
                        color: count > 0 ? "var(--text-primary)" : "var(--text-muted)",
                        fontSize: "0.7rem",
                        fontWeight: count > 0 ? 600 : 400,
                        cursor: "pointer",
                        padding: 0,
                      }}
                      title={`${subj} -> ${classSubjectIds[colIdx]}: ${count}`}
                    >
                      {count}
                    </button>
                  );
                })}
              </div>
            );
          })}
        </div>
      </div>

      {selectedCell !== null && (
        <div
          className="mono"
          style={{
            marginTop: "0.75rem",
            padding: "0.45rem 0.7rem",
            borderRadius: "6px",
            background: "var(--bg-subtle)",
            fontSize: "0.74rem",
            color: "var(--text-secondary)",
          }}
        >
          {classSubjectIds[selectedCell.row]} → {classSubjectIds[selectedCell.col]} ·{" "}
          <strong style={{ color: "var(--text-primary)" }}>
            {matrix[selectedCell.row]?.[selectedCell.col] ?? 0}
          </strong>{" "}
          {selectedCell.row === selectedCell.col ? "（命中）" : "（误判）"}
        </div>
      )}

      <details style={{ marginTop: "0.85rem", fontSize: "0.78rem" }}>
        <summary style={{ cursor: "pointer", color: "var(--text-secondary)", fontWeight: 500 }}>
          逐类指标 ({perSubjectMetrics.length})
        </summary>
        <table className="data-table tabular" style={{ marginTop: "0.5rem" }}>
          <thead>
            <tr>
              <th>人物</th>
              <th>分组</th>
              <th>样本</th>
              <th>Precision</th>
              <th>Recall</th>
              <th>F1</th>
            </tr>
          </thead>
          <tbody>
            {perSubjectMetrics.map((m) => (
              <tr key={m.class_index}>
                <td className="mono">{m.subject_id}</td>
                <td>{m.is_probe ? "★ Probe" : "Gallery"}</td>
                <td>{m.support}</td>
                <td>{(m.precision * 100).toFixed(1)}%</td>
                <td>{(m.recall * 100).toFixed(1)}%</td>
                <td>{(m.f1 * 100).toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </div>
  );
}
