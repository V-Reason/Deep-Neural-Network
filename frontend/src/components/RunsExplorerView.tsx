import { ChevronLeft, ChevronRight, Copy } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { ApiClientError, type DnnApiClient } from "../api/client";
import type { RunDetailDto, RunSummaryDto } from "../types/api";
import { ConfusionMatrixHeatmap } from "./ConfusionMatrixHeatmap";
import { ConvergenceChart } from "./ConvergenceChart";

interface RunsExplorerViewProps {
  apiClient: DnnApiClient;
}

const PAGE_LIMIT = 15;

function buildCliReproduceCommand(detail: RunDetailDto): string {
  const { sampling, feature, training } = detail.config;
  return [
    "uv run dnn train",
    `--engine ${detail.engine}`,
    `--dataset-source ${detail.dataset_source}`,
    `--seed ${detail.seed}`,
    `--gallery-size ${sampling.gallery_size}`,
    `--probe-size ${sampling.probe_size}`,
    `--feature-mode ${feature.feature_mode}`,
    `--pca-components ${feature.pca_components}`,
    ...(feature.whiten ? [] : ["--no-whiten"]),
    `--hidden-dim ${training.hidden_dim}`,
    `--activation ${training.activation}`,
    `--optimizer ${training.optimizer}`,
    `--learning-rate ${training.learning_rate}`,
    `--weight-decay ${training.weight_decay}`,
    `--epochs ${training.epochs}`,
    `--batch-size ${training.batch_size}`,
  ].join(" ");
}

export function RunsExplorerView({ apiClient }: RunsExplorerViewProps) {
  const [taskFilter, setTaskFilter] = useState<string>("");
  const [engineFilter, setEngineFilter] = useState<string>("");
  const [datasetFilter, setDatasetFilter] = useState<string>("");
  const [offset, setOffset] = useState<number>(0);

  const [runs, setRuns] = useState<RunSummaryDto[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [loadingList, setLoadingList] = useState<boolean>(true);
  const [listError, setListError] = useState<string | null>(null);

  const [selectedRunId, setSelectedRunId] = useState<string | null>(null);
  const [runDetail, setRunDetail] = useState<RunDetailDto | null>(null);
  const [loadingDetail, setLoadingDetail] = useState<boolean>(false);
  const [detailError, setDetailError] = useState<string | null>(null);
  const [copiedCmd, setCopiedCmd] = useState<boolean>(false);

  const fetchRuns = useCallback(async () => {
    setLoadingList(true);
    setListError(null);
    try {
      const res = await apiClient.listRuns({
        task_id: taskFilter || undefined,
        engine: engineFilter || undefined,
        dataset_source: datasetFilter || undefined,
        limit: PAGE_LIMIT,
        offset,
      });
      setRuns(res.items);
      setTotal(res.total);
    } catch (err) {
      setRuns([]);
      if (err instanceof ApiClientError) {
        setListError(`[${err.code}] ${err.message}`);
      } else {
        setListError(err instanceof Error ? err.message : "加载实验列表失败");
      }
    } finally {
      setLoadingList(false);
    }
  }, [apiClient, taskFilter, engineFilter, datasetFilter, offset]);

  useEffect(() => {
    void fetchRuns();
  }, [fetchRuns]);

  const handleSelectRun = async (runId: string) => {
    setSelectedRunId(runId);
    setLoadingDetail(true);
    setDetailError(null);
    try {
      const detail = await apiClient.getRunDetail(runId);
      setRunDetail(detail);
    } catch (err) {
      setRunDetail(null);
      if (err instanceof ApiClientError) {
        setDetailError(`[${err.code}] ${err.message}`);
      } else {
        setDetailError(err instanceof Error ? err.message : "加载运行详情失败");
      }
    } finally {
      setLoadingDetail(false);
    }
  };

  const currentPage = Math.floor(offset / PAGE_LIMIT) + 1;
  const totalPages = Math.max(1, Math.ceil(total / PAGE_LIMIT));

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
      <div className="page-header">
        <h2 className="page-title">实验记录</h2>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem" }}>
          <select
            className="select-input"
            aria-label="按任务筛选"
            value={taskFilter}
            onChange={(e) => {
              setOffset(0);
              setTaskFilter(e.target.value);
            }}
          >
            <option value="">全部任务</option>
            <option value="assgts_1_shallow_face">assgts_1_shallow_face</option>
            <option value="assgts_2_deep_vision">assgts_2_deep_vision</option>
          </select>
          <select
            className="select-input"
            aria-label="按引擎筛选"
            value={engineFilter}
            onChange={(e) => {
              setOffset(0);
              setEngineFilter(e.target.value);
            }}
          >
            <option value="">全部引擎</option>
            <option value="numpy_mlp">numpy_mlp</option>
            <option value="pytorch_mlp">pytorch_mlp</option>
          </select>
          <select
            className="select-input"
            aria-label="按数据源筛选"
            value={datasetFilter}
            onChange={(e) => {
              setOffset(0);
              setDatasetFilter(e.target.value);
            }}
          >
            <option value="">全部数据源</option>
            <option value="olivetti">olivetti</option>
            <option value="directory">directory</option>
          </select>
        </div>
      </div>

      <div className="card" style={{ padding: "0.75rem 1.25rem 1rem" }}>
        {listError && (
          <div className="alert-error" role="alert" style={{ marginBottom: "0.85rem" }}>
            {listError}
          </div>
        )}

        <div style={{ overflowX: "auto" }}>
          <table className="data-table tabular">
            <thead>
              <tr>
                <th>Run ID</th>
                <th>引擎</th>
                <th>数据源</th>
                <th>Seed</th>
                <th>配置</th>
                <th>准确率</th>
                <th>F1</th>
                <th>耗时</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {loadingList ? (
                <tr>
                  <td colSpan={9} style={{ textAlign: "center", color: "var(--text-muted)" }}>
                    加载中...
                  </td>
                </tr>
              ) : runs.length === 0 ? (
                <tr>
                  <td colSpan={9} style={{ textAlign: "center", color: "var(--text-muted)" }}>
                    暂无匹配记录
                  </td>
                </tr>
              ) : (
                runs.map((r) => {
                  const isNumpy = r.engine === "numpy_mlp";
                  const isSelected = selectedRunId === r.run_id;
                  return (
                    <tr
                      key={r.run_id}
                      onClick={() => void handleSelectRun(r.run_id)}
                      style={{
                        cursor: "pointer",
                        background: isSelected ? "var(--bg-subtle)" : undefined,
                      }}
                    >
                      <td className="mono">{r.run_id}</td>
                      <td>
                        <span className={`badge ${isNumpy ? "badge-numpy" : "badge-pytorch"}`}>
                          {r.engine}
                        </span>
                      </td>
                      <td className="mono">{r.dataset_source}</td>
                      <td className="mono">{r.seed}</td>
                      <td className="mono" style={{ color: "var(--text-secondary)" }}>
                        {r.feature_mode}({r.effective_feature_dim}) · {r.activation}-{r.hidden_dim}
                      </td>
                      <td className="mono" style={{ fontWeight: 600 }}>
                        {(r.primary_accuracy * 100).toFixed(2)}%
                      </td>
                      <td className="mono">{r.macro_f1.toFixed(4)}</td>
                      <td className="mono" style={{ color: "var(--text-secondary)" }}>
                        {r.train_duration_ms.toFixed(1)} ms
                      </td>
                      <td style={{ textAlign: "right" }}>
                        <button
                          type="button"
                          className={`btn ${isSelected ? "btn-primary" : "btn-ghost"}`}
                          onClick={(e) => {
                            e.stopPropagation();
                            void handleSelectRun(r.run_id);
                          }}
                        >
                          {isSelected ? "已选" : "详情"}
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        <div
          style={{
            marginTop: "0.85rem",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            fontSize: "0.78rem",
            color: "var(--text-secondary)",
          }}
        >
          <span className="tabular">
            {total} 条 · 第 {currentPage}/{totalPages} 页
          </span>
          <div style={{ display: "flex", gap: "0.4rem" }}>
            <button
              type="button"
              className="btn"
              disabled={offset === 0 || loadingList}
              onClick={() => setOffset((prev) => Math.max(0, prev - PAGE_LIMIT))}
            >
              <ChevronLeft size={14} />
              上一页
            </button>
            <button
              type="button"
              className="btn"
              disabled={offset + PAGE_LIMIT >= total || loadingList}
              onClick={() => setOffset((prev) => prev + PAGE_LIMIT)}
            >
              下一页
              <ChevronRight size={14} />
            </button>
          </div>
        </div>
      </div>

      {loadingDetail && (
        <div className="card meta-line">正在加载 {selectedRunId}...</div>
      )}

      {detailError && (
        <div className="alert-error" role="alert">
          {detailError}
        </div>
      )}

      {runDetail && !loadingDetail && (
        <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title mono">{runDetail.run_id}</h3>
                <div className="meta-line mono" style={{ marginTop: "0.2rem" }}>
                  {runDetail.created_at.slice(0, 19).replace("T", " ")} · {runDetail.status} ·{" "}
                  {runDetail.infer_latency_ms.toFixed(2)} ms/img · {runDetail.parameter_count} params
                </div>
              </div>
              <button
                type="button"
                className="btn"
                onClick={() => {
                  const cmd = buildCliReproduceCommand(runDetail);
                  void navigator.clipboard?.writeText(cmd);
                  setCopiedCmd(true);
                  setTimeout(() => setCopiedCmd(false), 1800);
                }}
              >
                <Copy size={13} />
                {copiedCmd ? "已复制" : "复制命令"}
              </button>
            </div>

            <div className="grid-kpi" style={{ marginBottom: "1rem" }}>
              <div className="kpi-card">
                <div className="kpi-label">特征工程</div>
                <div className="kpi-value" style={{ fontSize: "1.1rem" }}>
                  {runDetail.config.feature.feature_mode.toUpperCase()} {runDetail.config.feature.effective_output_dim}d
                </div>
                <div className="kpi-meta mono">
                  pca={runDetail.config.feature.pca_components}, whiten={String(runDetail.config.feature.whiten)}
                </div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">网络超参</div>
                <div className="kpi-value" style={{ fontSize: "1.1rem" }}>
                  {runDetail.config.training.activation}-{runDetail.config.training.hidden_dim} ·{" "}
                  {runDetail.config.training.optimizer}
                </div>
                <div className="kpi-meta mono">
                  lr={runDetail.config.training.learning_rate}, ep={runDetail.config.training.epochs}, bs=
                  {runDetail.config.training.batch_size}
                </div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">抽样划分</div>
                <div className="kpi-value" style={{ fontSize: "1.1rem" }}>
                  {runDetail.config.sampling.gallery_size} 库 / {runDetail.config.sampling.probe_size} 测
                </div>
                <div className="kpi-meta tabular">
                  train {runDetail.protocol.train_sample_count} · probe {runDetail.protocol.probe_sample_count}
                </div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">评估指标</div>
                <div className="kpi-value" style={{ fontSize: "1.1rem" }}>
                  {(runDetail.metrics.probe_accuracy * 100).toFixed(2)}%
                </div>
                <div className="kpi-meta tabular">
                  Top-3 {(runDetail.metrics.probe_top3_accuracy * 100).toFixed(1)}% · F1{" "}
                  {runDetail.metrics.macro_f1.toFixed(4)}
                </div>
              </div>
            </div>

            <div
              className="mono"
              style={{
                display: "grid",
                gridTemplateColumns: "92px 1fr",
                gap: "0.35rem 0.75rem",
                padding: "0.75rem 0.9rem",
                borderRadius: "6px",
                background: "var(--bg-subtle)",
                fontSize: "0.74rem",
                color: "var(--text-secondary)",
              }}
            >
              <span style={{ color: "var(--text-muted)" }}>SHA-256</span>
              <span style={{ wordBreak: "break-all", color: "var(--text-primary)" }}>
                {runDetail.artifact_sha256}
              </span>
              <span style={{ color: "var(--text-muted)" }}>Artifact</span>
              <span>{runDetail.artifact_dir}</span>
              <span style={{ color: "var(--text-muted)" }}>Gallery ({runDetail.protocol.selected_gallery_subjects.length})</span>
              <span>{runDetail.protocol.selected_gallery_subjects.join(", ")}</span>
              <span style={{ color: "var(--text-muted)" }}>Probe ({runDetail.protocol.selected_probe_subjects.length})</span>
              <span>{runDetail.protocol.selected_probe_subjects.join(", ")}</span>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h3 className="card-title">收敛曲线</h3>
            </div>
            <ConvergenceChart
              seriesList={[
                {
                  engine: runDetail.engine,
                  label: runDetail.engine === "numpy_mlp" ? "NumPy" : "PyTorch",
                  colorVar:
                    runDetail.engine === "numpy_mlp"
                      ? "var(--accent-numpy)"
                      : "var(--accent-pytorch)",
                  history: runDetail.metrics.epoch_history,
                },
              ]}
            />
          </div>

          <ConfusionMatrixHeatmap
            title="混淆矩阵"
            subtitle={runDetail.run_id}
            accentVar={
              runDetail.engine === "numpy_mlp" ? "var(--accent-numpy)" : "var(--accent-pytorch)"
            }
            matrix={runDetail.metrics.confusion_matrix}
            classSubjectIds={runDetail.protocol.class_subject_ids}
            probeClassIndices={runDetail.protocol.probe_class_indices}
            perSubjectMetrics={runDetail.metrics.per_subject_metrics}
          />
        </div>
      )}
    </div>
  );
}
