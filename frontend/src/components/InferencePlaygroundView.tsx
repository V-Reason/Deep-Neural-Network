import { AlertTriangle, CheckCircle2, Upload } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { ApiClientError, type DnnApiClient } from "../api/client";
import type {
  InferenceResponseDto,
  RunSummaryDto,
  SampleFaceItemDto,
} from "../types/api";

interface InferencePlaygroundViewProps {
  apiClient: DnnApiClient;
  samples: SampleFaceItemDto[];
  runs: RunSummaryDto[];
}

const MAX_UPLOAD_BYTES = 5 * 1024 * 1024;

export function InferencePlaygroundView({
  apiClient,
  samples,
  runs,
}: InferencePlaygroundViewProps) {
  const [compareBoth, setCompareBoth] = useState<boolean>(true);
  const [selectedRunId, setSelectedRunId] = useState<string>("");
  const [topK, setTopK] = useState<number>(5);
  const [selectedSample, setSelectedSample] = useState<SampleFaceItemDto | null>(null);
  const [localPreviewUrl, setLocalPreviewUrl] = useState<string | null>(null);
  const [results, setResults] = useState<InferenceResponseDto[]>([]);
  const [inferring, setInferring] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<{ code: string; message: string } | null>(null);
  const [dragging, setDragging] = useState<boolean>(false);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    return () => {
      if (localPreviewUrl && localPreviewUrl.startsWith("blob:")) {
        URL.revokeObjectURL(localPreviewUrl);
      }
    };
  }, [localPreviewUrl]);

  const updatePreviewUrl = (nextUrl: string) => {
    setLocalPreviewUrl((prev) => {
      if (prev && prev.startsWith("blob:")) {
        URL.revokeObjectURL(prev);
      }
      return nextUrl;
    });
  };

  const executeInference = async (
    file: File | Blob,
    filename: string,
    groundTruthSample: SampleFaceItemDto | null,
  ) => {
    setErrorMsg(null);
    if (file.size === 0) {
      setErrorMsg({ code: "EMPTY_FILE", message: "文件为空（0 字节）。" });
      return;
    }
    if (file.size > MAX_UPLOAD_BYTES) {
      setErrorMsg({
        code: "PAYLOAD_TOO_LARGE",
        message: `文件大小 (${(file.size / 1024 / 1024).toFixed(2)} MB) 超过 5 MB 上限。`,
      });
      return;
    }

    setInferring(true);
    setSelectedSample(groundTruthSample);
    try {
      if (compareBoth) {
        const [npRes, ptRes] = await Promise.all([
          apiClient.inferFace({ file, filename, engine: "numpy_mlp", topK }),
          apiClient.inferFace({ file, filename, engine: "pytorch_mlp", topK }),
        ]);
        setResults([npRes, ptRes]);
      } else {
        const single = await apiClient.inferFace({
          file,
          filename,
          runId: selectedRunId || undefined,
          topK,
        });
        setResults([single]);
      }
    } catch (err) {
      setResults([]);
      if (err instanceof ApiClientError) {
        setErrorMsg({ code: err.code, message: err.message });
      } else {
        setErrorMsg({
          code: "UNEXPECTED_ERROR",
          message: err instanceof Error ? err.message : "推理请求失败",
        });
      }
    } finally {
      setInferring(false);
    }
  };

  const handleLocalFile = (file: File) => {
    const objectUrl = URL.createObjectURL(file);
    updatePreviewUrl(objectUrl);
    void executeInference(file, file.name, null);
  };

  const handleSampleClick = async (sample: SampleFaceItemDto) => {
    setErrorMsg(null);
    setInferring(true);
    try {
      const blob = await apiClient.fetchSampleBlob(sample.sample_id);
      updatePreviewUrl(`data:image/png;base64,${sample.preview_png_base64}`);
      await executeInference(blob, `${sample.sample_id}.png`, sample);
    } catch (err) {
      setInferring(false);
      if (err instanceof ApiClientError) {
        setErrorMsg({ code: err.code, message: err.message });
      } else {
        setErrorMsg({
          code: "UNEXPECTED_ERROR",
          message: err instanceof Error ? err.message : "读取样本失败",
        });
      }
    }
  };

  return (
    <div className="grid-2col">
      <div className="card" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div className="card-header" style={{ marginBottom: 0 }}>
          <h2 className="card-title">输入图像</h2>
          <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
            <label
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: "0.35rem",
                fontSize: "0.78rem",
                color: "var(--text-secondary)",
              }}
            >
              <input
                type="checkbox"
                checked={compareBoth}
                onChange={(e) => setCompareBoth(e.target.checked)}
              />
              双引擎对比
            </label>
            <select
              className="select-input"
              aria-label="Top-K"
              value={topK}
              onChange={(e) => setTopK(Number(e.target.value))}
            >
              {[3, 5, 8, 10].map((k) => (
                <option key={k} value={k}>
                  Top-{k}
                </option>
              ))}
            </select>
          </div>
        </div>

        {!compareBoth && (
          <select
            className="select-input mono"
            value={selectedRunId}
            onChange={(e) => setSelectedRunId(e.target.value)}
            aria-label="选择目标运行模型"
          >
            <option value="">最新 COMPLETED 模型</option>
            {runs.map((r) => (
              <option key={r.run_id} value={r.run_id}>
                {r.run_id} ({r.engine}, {(r.primary_accuracy * 100).toFixed(1)}%)
              </option>
            ))}
          </select>
        )}

        <div
          className={`dropzone ${dragging ? "dragging" : ""}`}
          role="button"
          tabIndex={0}
          onClick={() => fileInputRef.current?.click()}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") fileInputRef.current?.click();
          }}
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            const f = e.dataTransfer.files?.[0];
            if (f) handleLocalFile(f);
          }}
        >
          <Upload size={20} style={{ color: "var(--text-muted)", marginBottom: "0.35rem" }} />
          <div style={{ fontWeight: 500, fontSize: "0.82rem" }}>拖拽或选择本地图片</div>
          <div className="meta-line" style={{ marginTop: "0.15rem" }}>
            PNG · JPG · PGM · BMP · ≤ 5 MB
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/png,image/jpeg,image/bmp,image/x-portable-graymap"
            style={{ display: "none" }}
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) handleLocalFile(f);
              e.target.value = "";
            }}
          />
        </div>

        <div>
          <div className="meta-line" style={{ marginBottom: "0.5rem" }}>
            内置样本
          </div>
          {samples.length === 0 ? (
            <p className="card-subtitle">暂无本地样本。</p>
          ) : (
            <div className="sample-strip">
              {samples.map((s) => (
                <button
                  key={s.sample_id}
                  type="button"
                  className={`sample-thumb-btn ${
                    selectedSample?.sample_id === s.sample_id ? "selected" : ""
                  }`}
                  disabled={inferring}
                  onClick={() => void handleSampleClick(s)}
                >
                  <img
                    src={`data:image/png;base64,${s.preview_png_base64}`}
                    alt={s.label}
                    width={48}
                    height={48}
                    className="pixel-face"
                  />
                  <span className="mono">{s.subject_id.replace("olivetti_", "s")}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        {errorMsg && (
          <div className="alert-error" role="alert">
            <div style={{ display: "flex", alignItems: "center", gap: "0.4rem", fontWeight: 600 }}>
              <AlertTriangle size={14} />
              <span className="mono">{errorMsg.code}</span>
            </div>
            <div style={{ marginTop: "0.2rem" }}>{errorMsg.message}</div>
          </div>
        )}
      </div>

      <div className="card" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div className="card-header" style={{ marginBottom: 0 }}>
          <h3 className="card-title">推理结果</h3>
          {inferring && <span className="meta-line">计算中...</span>}
        </div>

        {results.length === 0 && !inferring && (
          <div
            className="meta-line"
            style={{
              padding: "3rem 1rem",
              textAlign: "center",
              border: "1px dashed var(--border-subtle)",
              borderRadius: "6px",
            }}
          >
            点击左侧样本或上传图片开始推理
          </div>
        )}

        {results.length > 0 && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "0.9rem",
              padding: "0.7rem 0.85rem",
              borderRadius: "6px",
              background: "var(--bg-subtle)",
            }}
          >
            {localPreviewUrl && (
              <div style={{ textAlign: "center" }}>
                <img
                  src={localPreviewUrl}
                  alt="原始输入"
                  width={60}
                  height={60}
                  style={{
                    objectFit: "cover",
                    borderRadius: 4,
                    border: "1px solid var(--border-subtle)",
                  }}
                />
                <div className="meta-line" style={{ fontSize: "0.68rem" }}>
                  输入
                </div>
              </div>
            )}
            <div style={{ color: "var(--text-muted)" }}>→</div>
            <div style={{ textAlign: "center" }}>
              <img
                src={`data:image/png;base64,${results[0].preprocessed_preview_png_base64}`}
                alt="64x64 灰度张量"
                width={60}
                height={60}
                className="pixel-face"
              />
              <div className="meta-line" style={{ fontSize: "0.68rem" }}>
                64×64
              </div>
            </div>
            {selectedSample && (
              <div style={{ marginLeft: "auto", textAlign: "right" }}>
                <div className="meta-line">真实身份</div>
                <div className="mono" style={{ fontWeight: 600, fontSize: "0.88rem" }}>
                  {selectedSample.subject_id}
                </div>
              </div>
            )}
          </div>
        )}

        <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
          {results.map((res) => {
            const isNumpy = res.engine === "numpy_mlp";
            const accent = isNumpy ? "var(--accent-numpy)" : "var(--accent-pytorch)";
            const hitTruth =
              selectedSample !== null &&
              String(res.predicted_subject_id) === selectedSample.subject_id;
            return (
              <div
                key={res.run_id}
                style={{
                  border: "1px solid var(--border-subtle)",
                  borderRadius: "6px",
                  padding: "0.85rem 0.95rem",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    gap: "0.5rem",
                    marginBottom: "0.5rem",
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: "0.45rem" }}>
                    <span className="dot" style={{ background: accent }} />
                    <span style={{ fontWeight: 600, fontSize: "0.82rem" }}>
                      {isNumpy ? "NumPy" : "PyTorch"}
                    </span>
                    <span className="mono meta-line">{res.run_id}</span>
                  </div>
                  <span className="mono meta-line">{res.latency_ms.toFixed(2)} ms</span>
                </div>

                <div
                  style={{
                    display: "flex",
                    alignItems: "baseline",
                    justifyContent: "space-between",
                    marginBottom: "0.65rem",
                  }}
                >
                  <div>
                    <strong className="mono" style={{ fontSize: "1.05rem" }}>
                      {String(res.predicted_subject_id)}
                    </strong>{" "}
                    <span className="mono meta-line">
                      {(res.confidence * 100).toFixed(2)}%
                    </span>
                  </div>
                  {selectedSample && (
                    <span className={`badge ${hitTruth ? "badge-ok" : ""}`}>
                      <CheckCircle2 size={12} />
                      {hitTruth ? "命中" : "偏差"}
                    </span>
                  )}
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: "0.35rem" }}>
                  {res.top_k.map((item) => (
                    <div
                      key={item.rank}
                      className="tabular"
                      style={{
                        display: "grid",
                        gridTemplateColumns: "26px 96px 1fr 52px",
                        alignItems: "center",
                        gap: "0.5rem",
                        fontSize: "0.75rem",
                      }}
                    >
                      <span className="mono" style={{ color: "var(--text-muted)" }}>
                        #{item.rank}
                      </span>
                      <span className="mono">{item.subject_id}</span>
                      <div className="prob-bar-track">
                        <div
                          className="prob-bar-fill"
                          style={{
                            width: `${Math.max(1.5, item.confidence * 100).toFixed(1)}%`,
                            background: item.rank === 1 ? accent : "var(--text-muted)",
                          }}
                        />
                      </div>
                      <span className="mono" style={{ textAlign: "right", color: "var(--text-secondary)" }}>
                        {(item.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
