import { ChevronLeft, ChevronRight, Copy, Database, FileCode2, ShieldCheck } from "lucide-react";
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
  const parts = [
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
  ];
  return parts.join(" ");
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
      <div className="card">
        <div className="card-header">
          <div>
            <h2 className="card-title">
              <Database size={18} style={{ color: "var(--accent-numpy)" }} />
              实验历史台账（Experiment Runs Explorer）
            </h2>
            <p className="card-subtitle">
              基于 SQLite WAL 持久化台账检索全部历史运行，支持多维过滤与单次实验深度溯源
            </p>
          </div>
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
              <option value="">全部任务 (Tasks)</option>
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
              <option value="">全部引擎 (Engines)</option>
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
                <th>引擎 Engine</th>
                <th>数据源</th>
                <th>Seed</th>
                <th>特征 / 隐层</th>
                <th>Probe 准确率</th>
                <th>Macro-F1</th>
                <th>训练耗时</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              {loadingList ? (
                <tr>
                  <td colSpan={9} style={{ textAlign: "center", color: "var(--text-secondary)" }}>
                    正在加载实验历史台账...
                  </td>
                </tr>
              ) : runs.length === 0 ? (
                <tr>
                  <td colSpan={9} style={{ textAlign: "center", color: "var(--text-secondary)" }}>
                    当前筛选条件下暂无实验运行记录。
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
                        background: isSelected ? "var(--bg-elevated)" : undefined,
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
                      <td className="mono">
                        {r.feature_mode}({r.effective_feature_dim}) · {r.activation}-{r.hidden_dim}
                      </td>
                      <td className="mono" style={{ fontWeight: 700 }}>
                        {(r.primary_accuracy * 100).toFixed(2)}%
                      </td>
                      <td className="mono">{r.macro_f1.toFixed(4)}</td>
                      <td className="mono">{r.train_duration_ms.toFixed(1)} ms</td>
                      <td>
                        <button
                          type="button"
                          className={`btn ${isSelected ? "btn-primary" : ""}`}
                          onClick={(e) => {
                            e.stopPropagation();
                            void handleSelectRun(r.run_id);
                          }}
                        >
                          {isSelected ? "已选中" : "检视详情"}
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
            marginTop: "0.9rem",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: "0.75rem",
            fontSize: "0.8rem",
            color: "var(--text-secondary)",
          }}
        >
          <span className="tabular">
            共 {total} 条记录 · 第 {currentPage} / {totalPages} 页
          </span>
          <div style={{ display: "flex", gap: "0.5rem" }}>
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
        <div className="card">正在加载运行 {selectedRunId} 的完整超参、指纹与混淆矩阵...</div>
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
                <h3 className="card-title">
                  <FileCode2 size={17} style={{ color: "var(--accent-numpy)" }} />
                  运行深度检视：<span className="mono">{runDetail.run_id}</span>
                </h3>
                <p className="card-subtitle">
                  创建时间 {runDetail.created_at} · 状态 {runDetail.status} · 推理单图均耗{" "}
                  {runDetail.infer_latency_ms.toFixed(2)} ms · 参数量{" "}
                  {runDetail.parameter_count}
                </p>
              </div>
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => {
                  const cmd = buildCliReproduceCommand(runDetail);
                  void navigator.clipboard?.writeText(cmd);
                  setCopiedCmd(true);
                  setTimeout(() => setCopiedCmd(false), 1800);
                }}
              >
                <Copy size={14} />
                {copiedCmd ? "已复制 CLI 复现命令" : "复制 CLI 复现命令"}
              </button>
            </div>

            <div className="grid-kpi" style={{ marginBottom: "1rem" }}>
              <div className="kpi-card">
                <div className="kpi-label">特征预处理配置</div>
                <div className="kpi-value" style={{ fontSize: "1.15rem" }}>
                  {runDetail.config.feature.feature_mode.toUpperCase()} →{" "}
                  {runDetail.config.feature.effective_output_dim} 维
                </div>
                <div className="kpi-meta mono">
                  pca={runDetail.config.feature.pca_components}, whiten=
                  {String(runDetail.config.feature.whiten)}
                </div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">网络与优化器超参</div>
                <div className="kpi-value" style={{ fontSize: "1.15rem" }}>
                  {runDetail.config.training.activation.toUpperCase()}-
                  {runDetail.config.training.hidden_dim} · {runDetail.config.training.optimizer}
                </div>
                <div className="kpi-meta mono">
                  lr={runDetail.config.training.learning_rate}, wd=
                  {runDetail.config.training.weight_decay}, epochs=
                  {runDetail.config.training.epochs}, bs={runDetail.config.training.batch_size}
                </div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">作业 1 抽样协议</div>
                <div className="kpi-value" style={{ fontSize: "1.15rem" }}>
                  {runDetail.config.sampling.gallery_size} 人库 /{" "}
                  {runDetail.config.sampling.probe_size} 人测
                </div>
                <div className="kpi-meta tabular">
                  训练 {runDetail.protocol.train_sample_count} 张 · Probe 测试{" "}
                  {runDetail.protocol.probe_sample_count} 张
                </div>
              </div>
              <div className="kpi-card">
                <div className="kpi-label">指标总览 (Probe / Gallery)</div>
                <div className="kpi-value" style={{ fontSize: "1.15rem" }}>
                  {(runDetail.metrics.probe_accuracy * 100).toFixed(2)}%
                </div>
                <div className="kpi-meta tabular">
                  Top-3 {(runDetail.metrics.probe_top3_accuracy * 100).toFixed(1)}% · Gallery{" "}
                  {(runDetail.metrics.full_gallery_accuracy * 100).toFixed(1)}% · F1{" "}
                  {runDetail.metrics.macro_f1.toFixed(4)}
                </div>
              </div>
            </div>

            <div
              style={{
                display: "flex",
                flexDirection: "column",
                gap: "0.45rem",
                padding: "0.8rem 1rem",
                borderRadius: "9px",
                background: "var(--bg-subtle)",
                fontSize: "0.78rem",
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: "0.4rem", fontWeight: 600 }}>
                <ShieldCheck size={15} style={{ color: "var(--status-ok)" }} />
                产物 SHA-256 完整性指纹与目录
              </div>
              <div className="mono" style={{ wordBreak: "break-all" }}>
                SHA-256: {runDetail.artifact_sha256}
              </div>
              <div className="mono" style={{ color: "var(--text-secondary)" }}>
                Artifact Dir: {runDetail.artifact_dir}
              </div>
              <div className="mono" style={{ color: "var(--text-secondary)" }}>
                Gallery ({runDetail.protocol.selected_gallery_subjects.length}):{" "}
                {runDetail.protocol.selected_gallery_subjects.join(", ")}
              </div>
              <div className="mono" style={{ color: "var(--text-secondary)" }}>
                Probe ({runDetail.protocol.selected_probe_subjects.length}):{" "}
                {runDetail.protocol.selected_probe_subjects.join(", ")}
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h3 className="card-title">单次运行收敛轨迹</h3>
            </div>
            <ConvergenceChart
              seriesList={[
                {
                  engine: runDetail.engine,
                  label:
                    runDetail.engine === "numpy_mlp" ? "NumPy 手写 MLP" : "PyTorch 工程 MLP",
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
            title={`混淆矩阵与逐人指标 (${runDetail.run_id})`}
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
