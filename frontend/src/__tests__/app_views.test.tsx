import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiClientError, type DnnApiClient } from "../api/client";
import { App } from "../App";
import type {
  ComparisonDetailDto,
  ComparisonSummaryDto,
  HealthResponseDto,
  InferenceResponseDto,
  RunDetailDto,
  SampleFaceItemDto,
  TaskSpecDto,
} from "../types/api";

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

const TINY_PNG_B64 =
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO7Z0XQAAAAASUVORK5CYII=";

const mockHealth: HealthResponseDto = {
  status: "ok",
  service: "deep-neural-network-api",
  version: "0.1.0",
  active_phase: 1,
  database_connected: true,
  total_runs: 2,
  total_comparison_groups: 1,
  timestamp_utc: "2026-12-08T12:00:00+00:00",
};

const mockTasks: TaskSpecDto[] = [
  {
    task_id: "assgts_1_shallow_face",
    phase: 1,
    title: "Assignment 1: Shallow Face Recognition",
    status: "ACTIVE",
    input_shape: { channels: 1, height: 64, width: 64 },
    supported_engines: ["numpy_mlp", "pytorch_mlp"],
    description: "NumPy handcrafted vs PyTorch MLP on 64x64 faces.",
    run_count: 2,
  },
  {
    task_id: "assgts_2_deep_vision",
    phase: 2,
    title: "Assignment 2: Deep Vision Classification",
    status: "PLANNED",
    input_shape: { channels: 3, height: 128, width: 128 },
    supported_engines: ["pytorch_cnn"],
    description: "Reserved Phase 2 slot for animals, vehicles, and buildings.",
    run_count: 0,
  },
];

function makeRunDetail(engine: "numpy_mlp" | "pytorch_mlp"): RunDetailDto {
  const isNp = engine === "numpy_mlp";
  return {
    run_id: isNp ? "run_np_001" : "run_pt_001",
    task_id: "assgts_1_shallow_face",
    comparison_group_id: "cmp_001",
    engine,
    dataset_source: "olivetti",
    dataset_id: "olivetti_40x10",
    seed: 42,
    status: "COMPLETED",
    device: "cpu",
    primary_metric_name: "probe_accuracy",
    primary_accuracy: isNp ? 0.9 : 0.95,
    full_gallery_accuracy: isNp ? 0.91 : 0.94,
    macro_f1: isNp ? 0.895 : 0.948,
    train_duration_ms: isNp ? 120.5 : 223.0,
    infer_latency_ms: 1.25,
    parameter_count: 3916,
    gallery_size: 12,
    probe_size: 8,
    feature_mode: "pca",
    effective_feature_dim: 48,
    hidden_dim: 64,
    activation: "relu",
    optimizer: "adam",
    epochs: 120,
    created_at: "2026-12-08T10:00:00Z",
    artifact_dir: `data/artifacts/${isNp ? "run_np_001" : "run_pt_001"}`,
    artifact_sha256: isNp ? "a".repeat(64) : "b".repeat(64),
    config: {
      sampling: { seed: 42, gallery_size: 12, probe_size: 8, train_ratio: 0.7 },
      feature: {
        feature_mode: "pca",
        pca_components: 48,
        whiten: true,
        eps: 1e-6,
        effective_output_dim: 48,
      },
      training: {
        engine,
        hidden_dim: 64,
        activation: "relu",
        optimizer: "adam",
        learning_rate: 0.01,
        weight_decay: 0.001,
        epochs: 120,
        batch_size: 16,
        seed: 42,
        device: "cpu",
      },
    },
    protocol: {
      class_subject_ids: ["olivetti_01", "olivetti_02"],
      probe_class_indices: [0],
      selected_gallery_subjects: ["olivetti_01", "olivetti_02"],
      selected_probe_subjects: ["olivetti_01"],
      train_sample_count: 14,
      probe_sample_count: 6,
      gallery_test_sample_count: 6,
    },
    metrics: {
      probe_accuracy: isNp ? 0.9 : 0.95,
      probe_top3_accuracy: 1.0,
      full_gallery_accuracy: isNp ? 0.91 : 0.94,
      macro_f1: isNp ? 0.895 : 0.948,
      confusion_matrix: [
        [3, 1],
        [0, 2],
      ],
      per_subject_metrics: [
        {
          class_index: 0,
          subject_id: "olivetti_01",
          is_probe: true,
          precision: 1.0,
          recall: 0.75,
          f1: 0.857,
          support: 4,
        },
        {
          class_index: 1,
          subject_id: "olivetti_02",
          is_probe: false,
          precision: 0.667,
          recall: 1.0,
          f1: 0.8,
          support: 2,
        },
      ],
      epoch_history: [
        { epoch: 1, train_loss: 1.2, train_accuracy: 0.4, eval_loss: 1.3, eval_accuracy: 0.35 },
        { epoch: 2, train_loss: 0.3, train_accuracy: 0.95, eval_loss: 0.35, eval_accuracy: isNp ? 0.9 : 0.95 },
      ],
    },
  };
}

const npDetail = makeRunDetail("numpy_mlp");
const ptDetail = makeRunDetail("pytorch_mlp");

const mockComparisonSummary: ComparisonSummaryDto = {
  comparison_group_id: "cmp_001",
  task_id: "assgts_1_shallow_face",
  dataset_source: "olivetti",
  dataset_id: "olivetti_40x10",
  seed: 42,
  created_at: "2026-12-08T10:00:00Z",
  engines: ["numpy_mlp", "pytorch_mlp"],
  numpy_probe_accuracy: 0.9,
  pytorch_probe_accuracy: 0.95,
  delta: {
    numpy_run_id: "run_np_001",
    pytorch_run_id: "run_pt_001",
    probe_accuracy_diff_pytorch_minus_numpy: 0.05,
    macro_f1_diff_pytorch_minus_numpy: 0.053,
    train_speedup_numpy_over_pytorch: 1.85,
    higher_accuracy_engine: "pytorch_mlp",
    faster_train_engine: "numpy_mlp",
  },
};

const mockComparisonDetail: ComparisonDetailDto = {
  comparison_group_id: "cmp_001",
  task_id: "assgts_1_shallow_face",
  dataset_source: "olivetti",
  dataset_id: "olivetti_40x10",
  seed: 42,
  created_at: "2026-12-08T10:00:00Z",
  config_summary: npDetail.config,
  protocol: npDetail.protocol,
  runs: [npDetail, ptDetail],
  delta: mockComparisonSummary.delta,
};

const mockSamples: SampleFaceItemDto[] = [
  {
    sample_id: "olivetti_01_0",
    source: "olivetti",
    subject_id: "olivetti_01",
    label: "olivetti_01 #0",
    image_url: "/api/v1/samples/olivetti_01_0/image",
    preview_png_base64: TINY_PNG_B64,
  },
];

function createMockClient(overrides: Partial<DnnApiClient> = {}): DnnApiClient {
  const client = {
    getHealth: vi.fn(async () => mockHealth),
    listTasks: vi.fn(async () => ({ items: mockTasks })),
    listRuns: vi.fn(async () => ({
      total: 2,
      limit: 15,
      offset: 0,
      items: [npDetail, ptDetail],
    })),
    getRunDetail: vi.fn(async (runId: string) => (runId === "run_pt_001" ? ptDetail : npDetail)),
    listComparisons: vi.fn(async () => ({
      total: 1,
      limit: 20,
      offset: 0,
      items: [mockComparisonSummary],
    })),
    getLatestComparison: vi.fn(async () => mockComparisonDetail),
    getComparisonDetail: vi.fn(async () => mockComparisonDetail),
    listSamples: vi.fn(async () => ({ items: mockSamples })),
    fetchSampleBlob: vi.fn(
      async () => new Blob([new Uint8Array([137, 80, 78, 71])], { type: "image/png" }),
    ),
    inferFace: vi.fn(async (params): Promise<InferenceResponseDto> => ({
      run_id: params.engine === "pytorch_mlp" ? "run_pt_001" : "run_np_001",
      task_id: "assgts_1_shallow_face",
      engine: params.engine ?? "numpy_mlp",
      dataset_source: "olivetti",
      predicted_class_index: 0,
      predicted_subject_id: "olivetti_01",
      confidence: params.engine === "pytorch_mlp" ? 0.96 : 0.92,
      latency_ms: 1.4,
      filename: params.filename ?? "sample.png",
      top_k: [
        { rank: 1, class_index: 0, subject_id: "olivetti_01", confidence: 0.92 },
        { rank: 2, class_index: 1, subject_id: "olivetti_02", confidence: 0.08 },
      ],
      preprocessed_preview_png_base64: TINY_PNG_B64,
    })),
    ...overrides,
  };
  return client as unknown as DnnApiClient;
}

function findButtonByText(container: HTMLElement, text: string): HTMLButtonElement {
  const btn = Array.from(container.querySelectorAll("button")).find((b) =>
    b.textContent?.includes(text),
  );
  if (!btn) {
    throw new Error(`Button containing "${text}" not found`);
  }
  return btn;
}

describe("Deep Neural Network Studio Views", () => {
  let container: HTMLDivElement;
  let root: Root;

  beforeEach(() => {
    container = document.createElement("div");
    document.body.appendChild(container);
    root = createRoot(container);
  });

  afterEach(async () => {
    await act(async () => {
      root.unmount();
    });
    container.remove();
    vi.restoreAllMocks();
  });

  it("renders comparison dashboard, SVG convergence chart, heatmap probe, and theme toggle", async () => {
    const client = createMockClient();
    await act(async () => {
      root.render(<App apiClient={client} />);
    });

    expect(container.textContent).toContain("90.00%");
    expect(container.textContent).toContain("95.00%");
    expect(container.textContent).toContain("+5.00 pp");
    expect(container.textContent).toContain("1.85x");
    expect(container.querySelector('svg[role="img"]')).not.toBeNull();

    // Switch convergence chart to Loss mode
    await act(async () => {
      findButtonByText(container, "损失曲线 Loss").click();
    });
    expect(container.querySelector('svg[aria-label="Epoch loss convergence chart"]')).not.toBeNull();

    // Click confusion matrix cell (0,1) -> off-diagonal misprediction probe
    const cellButtons = Array.from(container.querySelectorAll("button")).filter(
      (b) => b.title.includes("真实 olivetti_01 -> 预测 olivetti_02"),
    );
    expect(cellButtons.length).toBeGreaterThan(0);
    await act(async () => {
      cellButtons[0].click();
    });
    expect(container.textContent).toContain("单元格探针");
    expect(container.textContent).toContain("跨类混淆误判");

    // Toggle dark/light theme
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
    await act(async () => {
      findButtonByText(container, "浅色报告态").click();
    });
    expect(document.documentElement.getAttribute("data-theme")).toBe("light");
    await act(async () => {
      findButtonByText(container, "深色实验室").click();
    });
    expect(document.documentElement.getAttribute("data-theme")).toBe("dark");
  });

  it("renders empty-state CLI guidance when no comparison groups exist", async () => {
    const client = createMockClient({
      listComparisons: vi.fn(async () => ({ total: 0, limit: 20, offset: 0, items: [] })),
    });
    await act(async () => {
      root.render(<App apiClient={client} />);
    });

    expect(container.textContent).toContain("尚未检测到双引擎配对对比实验记录");
    expect(container.textContent).toContain("uv run dnn compare");
  });

  it("runs dual-engine inference on sample click and displays ApiClientError alerts", async () => {
    const client = createMockClient();
    await act(async () => {
      root.render(<App apiClient={client} />);
    });

    await act(async () => {
      findButtonByText(container, "实时推理实验室").click();
    });

    const sampleBtn = container.querySelector(".sample-thumb-btn") as HTMLButtonElement | null;
    expect(sampleBtn).not.toBeNull();
    await act(async () => {
      sampleBtn?.click();
    });

    expect(client.inferFace).toHaveBeenCalledTimes(2);
    expect(container.textContent).toContain("64×64 灰度张量");
    expect(container.textContent).toContain("命中真实人物");
    expect(container.textContent).toContain("96.00%");

    // Simulate backend ApiClientError on subsequent click
    (client.inferFace as ReturnType<typeof vi.fn>).mockRejectedValueOnce(
      new ApiClientError(415, "UNSUPPORTED_MEDIA_TYPE", "Unsupported image MIME type."),
    );
    await act(async () => {
      sampleBtn?.click();
    });
    const alert = container.querySelector('[role="alert"]');
    expect(alert?.textContent).toContain("UNSUPPORTED_MEDIA_TYPE");
  });

  it("filters runs, loads run detail, and shows overview with Phase 2 PLANNED slot", async () => {
    const client = createMockClient();
    await act(async () => {
      root.render(<App apiClient={client} />);
    });

    // Runs Explorer view
    await act(async () => {
      findButtonByText(container, "实验历史台账").click();
    });
    expect(container.textContent).toContain("run_np_001");
    expect(container.textContent).toContain("run_pt_001");

    await act(async () => {
      findButtonByText(container, "检视详情").click();
    });
    expect(client.getRunDetail).toHaveBeenCalledWith("run_np_001");
    expect(container.textContent).toContain("SHA-256");
    expect(container.textContent).toContain("复制 CLI 复现命令");

    // Overview & Phase 2 Extension Slot view
    await act(async () => {
      findButtonByText(container, "总览与扩展架构").click();
    });
    expect(container.textContent).toContain("assgts_1_shallow_face");
    expect(container.textContent).toContain("assgts_2_deep_vision");
    expect(container.textContent).toContain("PLANNED · Phase 2 扩展槽");

    // Navigate back via quick action button
    await act(async () => {
      findButtonByText(container, "前往双引擎看板").click();
    });
    expect(container.textContent).toContain("NumPy 纯手写浅层网络 vs PyTorch 工程版同基准对照");
  });
});
