import { AlertTriangle, CheckCircle2, Sparkles, Upload } from "lucide-react";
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
      setErrorMsg({ code: "EMPTY_FILE", message: "所选图片文件为空（0 字节）。" });
      return;
    }
    if (file.size > MAX_UPLOAD_BYTES) {
      setErrorMsg({
        code: "PAYLOAD_TOO_LARGE",
        message: `图片大小 (${(file.size / 1024 / 1024).toFixed(2)} MB) 超过 5 MB 安全上限。`,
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
          message: err instanceof Error ? err.message : "读取样本图像失败",
        });
      }
    }
  };

  return (
    <div className="grid-2col">
      <div className="card" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div>
          <h2 className="card-title">
            <Sparkles size={18} style={{ color: "var(--accent-numpy)" }} />
            实时人脸推理实验室（Inference Playground）
          </h2>
          <p className="card-subtitle">
            上传本地人脸图像或点击内置标准样本，实时校验 SHA-256 产物并运行 64×64 灰度特征推理
          </p>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.75rem", alignItems: "center" }}>
          <label style={{ display: "flex", alignItems: "center", gap: "0.4rem", fontSize: "0.82rem" }}>
            <input
              type="checkbox"
              checked={compareBoth}
              onChange={(e) => setCompareBoth(e.target.checked)}
            />
            <strong>双引擎同图并发对比 (NumPy vs PyTorch)</strong>
          </label>

          {!compareBoth && (
            <select
              className="select-input mono"
              value={selectedRunId}
              onChange={(e) => setSelectedRunId(e.target.value)}
              aria-label="选择目标运行模型"
            >
              <option value="">自动选择最新 COMPLETED 运行</option>
              {runs.map((r) => (
                <option key={r.run_id} value={r.run_id}>
                  {r.run_id} ({r.engine}, acc={(r.primary_accuracy * 100).toFixed(1)}%)
                </option>
              ))}
            </select>
          )}

          <label style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
            Top-K:{" "}
            <select
              className="select-input"
              value={topK}
              onChange={(e) => setTopK(Number(e.target.value))}
            >
              {[3, 5, 8, 10].map((k) => (
                <option key={k} value={k}>
                  Top-{k}
                </option>
              ))}
            </select>
          </label>
        </div>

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
          <Upload size={26} style={{ color: "var(--accent-numpy)", marginBottom: "0.35rem" }} />
          <div style={{ fontWeight: 600, fontSize: "0.88rem" }}>
            拖拽人脸图片至此，或点击选择本地文件
          </div>
          <div className="card-subtitle">
            支持 PNG / JPEG / PGM / BMP · 单文件上限 5 MB · 后端自动完成灰度化与双线性重采样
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
          <div
            style={{
              fontSize: "0.78rem",
              fontWeight: 600,
              color: "var(--text-secondary)",
              marginBottom: "0.5rem",
            }}
          >
            内置标准库测试人脸（一键点击即走真实 `/api/v1/infer` 上传推理链路）：
          </div>
          {samples.length === 0 ? (
            <p className="card-subtitle">暂无本地缓存样本（执行一次 dnn compare 后自动就绪）。</p>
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
                    width={52}
                    height={52}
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
            <div style={{ display: "flex", alignItems: "center", gap: "0.45rem", fontWeight: 700 }}>
              <AlertTriangle size={16} />
              <span className="mono">[{errorMsg.code}]</span>
            </div>
            <div style={{ marginTop: "0.25rem" }}>{errorMsg.message}</div>
          </div>
        )}
      </div>

      <div className="card" style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div className="card-header" style={{ marginBottom: 0 }}>
          <div>
            <h3 className="card-title">实时推理输出与 64×64 预处理张量预览</h3>
            <p className="card-subtitle">
              {inferring
                ? "正在执行 SHA-256 产物完整性校验与前向传播..."
                : results.length > 0
                  ? `已完成 ${results.length} 个引擎模型的实时 Top-${topK} 置信度预测`
                  : "请选择左侧内置测试人脸或上传本地图片开始推理"}
            </p>
          </div>
        </div>

        {results.length > 0 && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "1rem",
              padding: "0.75rem",
              borderRadius: "9px",
              background: "var(--bg-subtle)",
            }}
          >
            {localPreviewUrl && (
              <div style={{ textAlign: "center" }}>
                <img
                  src={localPreviewUrl}
                  alt="原始输入"
                  width={72}
                  height={72}
                  style={{ objectFit: "cover", borderRadius: 6, border: "1px solid var(--border-strong)" }}
                />
                <div className="card-subtitle" style={{ fontSize: "0.7rem" }}>原始输入</div>
              </div>
            )}
            <div style={{ color: "var(--text-muted)", fontWeight: 700 }}>→</div>
            <div style={{ textAlign: "center" }}>
              <img
                src={`data:image/png;base64,${results[0].preprocessed_preview_png_base64}`}
                alt="64x64 归一化张量"
                width={72}
                height={72}
                className="pixel-face"
              />
              <div className="card-subtitle" style={{ fontSize: "0.7rem" }}>64×64 灰度张量</div>
            </div>
            {selectedSample && (
              <div style={{ marginLeft: "auto", fontSize: "0.8rem" }}>
                <div style={{ color: "var(--text-secondary)" }}>样本真实身份 Ground Truth</div>
                <div className="mono" style={{ fontWeight: 700, fontSize: "0.95rem" }}>
                  {selectedSample.subject_id}
                </div>
              </div>
            )}
          </div>
        )}

        <div style={{ display: "flex", flexDirection: "column", gap: "0.9rem" }}>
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
                  borderRadius: "10px",
                  padding: "0.9rem 1rem",
                  background: "var(--bg-subtle)",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    flexWrap: "wrap",
                    justifyContent: "space-between",
                    alignItems: "center",
                    gap: "0.5rem",
                    marginBottom: "0.65rem",
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
                    <span className={`badge ${isNumpy ? "badge-numpy" : "badge-pytorch"}`}>
                      {isNumpy ? "NumPy 手写版" : "PyTorch 工程版"}
                    </span>
                    <span className="mono" style={{ fontSize: "0.74rem", color: "var(--text-secondary)" }}>
                      {res.run_id}
                    </span>
                  </div>
                  <span className="mono" style={{ fontSize: "0.76rem", color: "var(--text-secondary)" }}>
                    延迟 {res.latency_ms.toFixed(2)} ms
                  </span>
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
                    <span style={{ fontSize: "0.78rem", color: "var(--text-secondary)" }}>
                      Top-1 预测身份：
                    </span>
                    <strong className="mono" style={{ fontSize: "1.15rem", color: accent }}>
                      {String(res.predicted_subject_id)}
                    </strong>{" "}
                    <span className="mono" style={{ fontSize: "0.85rem" }}>
                      ({(res.confidence * 100).toFixed(2)}%)
                    </span>
                  </div>
                  {selectedSample && (
                    <span className={`badge ${hitTruth ? "badge-ok" : ""}`}>
                      <CheckCircle2 size={13} />
                      {hitTruth ? "命中真实人物" : "与样本标签不同"}
                    </span>
                  )}
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: "0.4rem" }}>
                  {res.top_k.map((item) => (
                    <div
                      key={item.rank}
                      className="tabular"
                      style={{
                        display: "grid",
                        gridTemplateColumns: "32px 110px 1fr 62px",
                        alignItems: "center",
                        gap: "0.5rem",
                        fontSize: "0.77rem",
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
                      <span className="mono" style={{ textAlign: "right" }}>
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
