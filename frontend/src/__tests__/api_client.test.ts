import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiClientError, DnnApiClient } from "../api/client";

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("DnnApiClient", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("calls /api/v1/health and /api/v1/tasks", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(
        jsonResponse({
          status: "ok",
          service: "deep-neural-network-api",
          version: "0.1.0",
          active_phase: 1,
          database_connected: true,
          total_runs: 4,
          total_comparison_groups: 2,
          timestamp_utc: "2026-12-08T00:00:00+00:00",
        }),
      )
      .mockResolvedValueOnce(
        jsonResponse({
          items: [
            {
              task_id: "assgts_1_shallow_face",
              phase: 1,
              title: "Shallow Face Recognition",
              status: "ACTIVE",
              input_shape: { channels: 1, height: 64, width: 64 },
              supported_engines: ["numpy_mlp", "pytorch_mlp"],
              description: "Phase 1 task",
              run_count: 4,
            },
          ],
        }),
      );

    const client = new DnnApiClient("http://127.0.0.1:8000");
    const health = await client.getHealth();
    const tasks = await client.listTasks();

    expect(health.total_runs).toBe(4);
    expect(tasks.items).toHaveLength(1);
    expect(fetchSpy).toHaveBeenNthCalledWith(
      1,
      "http://127.0.0.1:8000/api/v1/health",
      expect.objectContaining({ signal: expect.any(AbortSignal) }),
    );
    expect(fetchSpy).toHaveBeenNthCalledWith(
      2,
      "http://127.0.0.1:8000/api/v1/tasks",
      expect.objectContaining({ signal: expect.any(AbortSignal) }),
    );
  });

  it("encodes query parameters for listRuns and path segments for details", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(jsonResponse({ total: 0, limit: 15, offset: 30, items: [] }))
      .mockResolvedValueOnce(jsonResponse({ run_id: "run/1" }))
      .mockResolvedValueOnce(jsonResponse({ comparison_group_id: "cmp_1" }));

    const client = new DnnApiClient("");
    await client.listRuns({
      task_id: "assgts_1_shallow_face",
      engine: "numpy_mlp",
      dataset_source: "olivetti",
      limit: 15,
      offset: 30,
    });
    await client.getRunDetail("run/1");
    await client.getLatestComparison({ task_id: "assgts_1_shallow_face" });

    expect(fetchSpy.mock.calls[0]?.[0]).toBe(
      "/api/v1/runs?task_id=assgts_1_shallow_face&engine=numpy_mlp&dataset_source=olivetti&limit=15&offset=30",
    );
    expect(fetchSpy.mock.calls[1]?.[0]).toBe("/api/v1/runs/run%2F1");
    expect(fetchSpy.mock.calls[2]?.[0]).toBe(
      "/api/v1/comparisons/latest?task_id=assgts_1_shallow_face",
    );
  });

  it("submits multipart FormData on inferFace", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      jsonResponse({
        run_id: "run_np_1",
        task_id: "assgts_1_shallow_face",
        engine: "numpy_mlp",
        dataset_source: "olivetti",
        predicted_class_index: 2,
        predicted_subject_id: "olivetti_03",
        confidence: 0.94,
        latency_ms: 1.8,
        filename: "face.png",
        top_k: [
          { rank: 1, class_index: 2, subject_id: "olivetti_03", confidence: 0.94 },
        ],
        preprocessed_preview_png_base64: "AAAA",
      }),
    );

    const client = new DnnApiClient();
    const blob = new Blob([new Uint8Array([1, 2, 3, 4])], { type: "image/png" });
    const res = await client.inferFace({
      file: blob,
      filename: "face.png",
      runId: "run_np_1",
      engine: "numpy_mlp",
      topK: 5,
    });

    expect(res.predicted_subject_id).toBe("olivetti_03");
    const callInit = fetchSpy.mock.calls[0]?.[1];
    expect(callInit?.method).toBe("POST");
    expect(callInit?.body).toBeInstanceOf(FormData);
    const form = callInit?.body as FormData;
    expect(form.get("run_id")).toBe("run_np_1");
    expect(form.get("engine")).toBe("numpy_mlp");
    expect(form.get("top_k")).toBe("5");
    expect(form.get("file")).toBeTruthy();
  });

  it.each([
    [400, "VALIDATION_ERROR", "Invalid sampling parameters."],
    [404, "RESOURCE_NOT_FOUND", "Comparison group was not found."],
    [409, "ARTIFACT_INTEGRITY_ERROR", "Artifact SHA-256 mismatch."],
    [413, "UPLOAD_TOO_LARGE", "Uploaded image exceeds 5 MiB limit."],
    [415, "UNSUPPORTED_MEDIA_TYPE", "Unsupported image MIME type."],
    [422, "REQUEST_VALIDATION_ERROR", "Validation failed for field top_k."],
  ])("parses backend ErrorResponseDto envelope for HTTP %i", async (status, code, message) => {
    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      jsonResponse(
        {
          error: {
            code,
            message,
            details: [{ field: "test", reason: "mock" }],
          },
        },
        status,
      ),
    );

    const client = new DnnApiClient();
    await expect(client.getHealth()).rejects.toMatchObject({
      name: "ApiClientError",
      statusCode: status,
      code,
      message,
      details: [{ field: "test", reason: "mock" }],
    });
  });

  it("maps AbortError to REQUEST_TIMEOUT ApiClientError", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValueOnce(
      new DOMException("Aborted", "AbortError"),
    );

    const client = new DnnApiClient("", 10);
    await expect(client.getHealth()).rejects.toBeInstanceOf(ApiClientError);
    await vi
      .spyOn(globalThis, "fetch")
      .mockRejectedValueOnce(new DOMException("Aborted", "AbortError"));
    await expect(client.getHealth()).rejects.toMatchObject({
      statusCode: 0,
      code: "REQUEST_TIMEOUT",
    });
  });
});
