import type {
  ComparisonDetailDto,
  ComparisonGroupListResponseDto,
  EngineKind,
  ErrorDetailDto,
  HealthResponseDto,
  InferenceResponseDto,
  PaginatedRunListResponseDto,
  RunDetailDto,
  SampleFaceListResponseDto,
  TaskListResponseDto,
} from "../types/api";

export class ApiClientError extends Error {
  public readonly statusCode: number;
  public readonly code: string;
  public readonly details: Array<Record<string, unknown>> | null;

  constructor(
    statusCode: number,
    code: string,
    message: string,
    details: Array<Record<string, unknown>> | null = null,
  ) {
    super(message);
    this.name = "ApiClientError";
    this.statusCode = statusCode;
    this.code = code;
    this.details = details;
  }
}

export interface RunsFilterParams {
  task_id?: string;
  engine?: string;
  dataset_source?: string;
  comparison_group_id?: string;
  limit?: number;
  offset?: number;
}

export interface InferRequestParams {
  file: File | Blob;
  filename?: string;
  runId?: string;
  engine?: EngineKind;
  topK?: number;
}

function isErrorEnvelope(payload: unknown): payload is { error: ErrorDetailDto } {
  if (typeof payload !== "object" || payload === null || !("error" in payload)) {
    return false;
  }
  const inner = (payload as { error: unknown }).error;
  return (
    typeof inner === "object" &&
    inner !== null &&
    typeof (inner as ErrorDetailDto).code === "string" &&
    typeof (inner as ErrorDetailDto).message === "string"
  );
}

export class DnnApiClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;

  constructor(baseUrl?: string, timeoutMs = 15000) {
    const envBase =
      typeof import.meta !== "undefined" && import.meta.env?.VITE_API_BASE_URL
        ? String(import.meta.env.VITE_API_BASE_URL)
        : "";
    this.baseUrl = (baseUrl ?? envBase).replace(/\/+$/, "");
    this.timeoutMs = timeoutMs;
  }

  public async getHealth(): Promise<HealthResponseDto> {
    return this.requestJson<HealthResponseDto>("/api/v1/health");
  }

  public async listTasks(): Promise<TaskListResponseDto> {
    return this.requestJson<TaskListResponseDto>("/api/v1/tasks");
  }

  public async listRuns(params: RunsFilterParams = {}): Promise<PaginatedRunListResponseDto> {
    const qs = this.buildQuery({
      task_id: params.task_id,
      engine: params.engine,
      dataset_source: params.dataset_source,
      comparison_group_id: params.comparison_group_id,
      limit: params.limit,
      offset: params.offset,
    });
    return this.requestJson<PaginatedRunListResponseDto>(`/api/v1/runs${qs}`);
  }

  public async getRunDetail(runId: string): Promise<RunDetailDto> {
    return this.requestJson<RunDetailDto>(`/api/v1/runs/${encodeURIComponent(runId)}`);
  }

  public async listComparisons(
    params: { task_id?: string; dataset_source?: string; limit?: number; offset?: number } = {},
  ): Promise<ComparisonGroupListResponseDto> {
    const qs = this.buildQuery(params);
    return this.requestJson<ComparisonGroupListResponseDto>(`/api/v1/comparisons${qs}`);
  }

  public async getLatestComparison(
    params: { task_id?: string; dataset_source?: string } = {},
  ): Promise<ComparisonDetailDto> {
    const qs = this.buildQuery(params);
    return this.requestJson<ComparisonDetailDto>(`/api/v1/comparisons/latest${qs}`);
  }

  public async getComparisonDetail(groupId: string): Promise<ComparisonDetailDto> {
    return this.requestJson<ComparisonDetailDto>(
      `/api/v1/comparisons/${encodeURIComponent(groupId)}`,
    );
  }

  public async listSamples(limit = 12): Promise<SampleFaceListResponseDto> {
    return this.requestJson<SampleFaceListResponseDto>(`/api/v1/samples?limit=${limit}`);
  }

  public async fetchSampleBlob(sampleId: string): Promise<Blob> {
    const res = await this.rawFetch(
      `/api/v1/samples/${encodeURIComponent(sampleId)}/image`,
      { method: "GET" },
    );
    if (!res.ok) {
      await this.throwParsedError(res);
    }
    return res.blob();
  }

  public async inferFace(params: InferRequestParams): Promise<InferenceResponseDto> {
    const form = new FormData();
    const fname =
      params.filename ?? (params.file instanceof File ? params.file.name : "sample.png");
    form.append("file", params.file, fname);
    if (params.runId) {
      form.append("run_id", params.runId);
    }
    if (params.engine) {
      form.append("engine", params.engine);
    }
    form.append("top_k", String(params.topK ?? 5));

    return this.requestJson<InferenceResponseDto>("/api/v1/infer", {
      method: "POST",
      body: form,
    });
  }

  private buildQuery(record: Record<string, string | number | undefined>): string {
    const sp = new URLSearchParams();
    for (const [key, val] of Object.entries(record)) {
      if (val !== undefined && val !== "") {
        sp.set(key, String(val));
      }
    }
    const str = sp.toString();
    return str ? `?${str}` : "";
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<T> {
    const res = await this.rawFetch(path, init);
    if (!res.ok) {
      await this.throwParsedError(res);
    }
    return (await res.json()) as T;
  }

  private async rawFetch(path: string, init?: RequestInit): Promise<Response> {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);
    try {
      return await fetch(`${this.baseUrl}${path}`, {
        ...init,
        signal: controller.signal,
      });
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        throw new ApiClientError(0, "REQUEST_TIMEOUT", "请求后端服务超时，请确认 dnn serve 已启动。");
      }
      throw new ApiClientError(
        0,
        "NETWORK_ERROR",
        err instanceof Error ? err.message : "无法连接后端 API 服务。",
      );
    } finally {
      clearTimeout(timer);
    }
  }

  private async throwParsedError(res: Response): Promise<never> {
    let payload: unknown = null;
    try {
      payload = await res.json();
    } catch {
      payload = null;
    }
    if (isErrorEnvelope(payload)) {
      throw new ApiClientError(
        res.status,
        payload.error.code,
        payload.error.message,
        payload.error.details,
      );
    }
    throw new ApiClientError(
      res.status,
      `HTTP_${res.status}`,
      `HTTP 请求失败（状态码 ${res.status}）`,
    );
  }
}

export const defaultApiClient = new DnnApiClient();
