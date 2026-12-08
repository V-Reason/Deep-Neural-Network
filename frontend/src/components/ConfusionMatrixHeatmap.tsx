import { useState } from "react";
import type { SubjectMetricDto } from "../types/api";

interface ConfusionMatrixHeatmapProps {
  title: string;
  accentVar: string;
  matrix: number[][];
  classSubjectIds: string[];
  probeClassIndices: number[];
  perSubjectMetrics: SubjectMetricDto[];
}

export function ConfusionMatrixHeatmap({
  title,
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
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: "50%",
                background: accentVar,
                display: "inline-block",
              }}
            />
            {title}
          </h3>
          <p className="card-subtitle">
            行: 真实人物 (带 ★ 为随机抽中 Probe 测试人物) · 列: 样本库 K 类预测结果
          </p>
        </div>
      </div>

      <div style={{ overflowX: "auto" }}>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: `84px repeat(${classSubjectIds.length}, minmax(28px, 1fr))`,
            gap: "3px",
            fontSize: "0.72rem",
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
                fontSize: "0.66rem",
                overflow: "hidden",
                textOverflow: "ellipsis",
              }}
              title={`预测类 #${colIdx}: ${subj}`}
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
                    fontSize: "0.7rem",
                    color: isProbe ? "var(--text-primary)" : "var(--text-muted)",
                    fontWeight: isProbe ? 700 : 400,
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
                  const intensity = count > 0 ? 0.18 + 0.72 * (count / maxCount) : 0;
                  const bg =
                    count === 0
                      ? "var(--bg-subtle)"
                      : isDiag
                        ? `rgba(52, 211, 153, ${intensity.toFixed(2)})`
                        : `rgba(251, 113, 133, ${intensity.toFixed(2)})`;
                  return (
                    <button
                      key={`cell-${rowIdx}-${colIdx}`}
                      type="button"
                      className="mono"
                      onClick={() => setSelectedCell({ row: rowIdx, col: colIdx })}
                      style={{
                        aspectRatio: "1 / 1",
                        border: "1px solid var(--border-subtle)",
                        borderRadius: "4px",
                        background: bg,
                        color: count > 0 ? "var(--text-primary)" : "var(--text-muted)",
                        fontSize: "0.72rem",
                        fontWeight: count > 0 ? 700 : 400,
                        cursor: "pointer",
                        padding: 0,
                      }}
                      title={`真实 ${subj} -> 预测 ${classSubjectIds[colIdx]}: ${count}`}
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
            padding: "0.5rem 0.75rem",
            borderRadius: "7px",
            background: "var(--bg-subtle)",
            fontSize: "0.76rem",
          }}
        >
          单元格探针：真实人物{" "}
          <strong>{classSubjectIds[selectedCell.row]}</strong> → 预测为{" "}
          <strong>{classSubjectIds[selectedCell.col]}</strong>，样本数 ={" "}
          <strong>{matrix[selectedCell.row]?.[selectedCell.col] ?? 0}</strong>
          {selectedCell.row === selectedCell.col ? "（对角线正确识别）" : "（跨类混淆误判）"}
        </div>
      )}

      <details style={{ marginTop: "0.85rem", fontSize: "0.8rem" }}>
        <summary style={{ cursor: "pointer", color: "var(--text-secondary)", fontWeight: 600 }}>
          展开逐人 Precision / Recall / F1 明细（共 {perSubjectMetrics.length} 类）
        </summary>
        <table className="data-table tabular" style={{ marginTop: "0.5rem" }}>
          <thead>
            <tr>
              <th>人物 ID</th>
              <th>角色</th>
              <th>Support</th>
              <th>Precision</th>
              <th>Recall</th>
              <th>F1</th>
            </tr>
          </thead>
          <tbody>
            {perSubjectMetrics.map((m) => (
              <tr key={m.class_index}>
                <td className="mono">{m.subject_id}</td>
                <td>{m.is_probe ? "★ Probe 测试" : "Gallery 样本库"}</td>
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
