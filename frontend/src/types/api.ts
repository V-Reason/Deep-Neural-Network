/**
 * Strict TypeScript mirror of FastAPI Pydantic v2 DTOs (`interfaces/api/schemas.py`).
 */

export type TaskStatus = "ACTIVE" | "PLANNED";
export type EngineKind = "numpy_mlp" | "pytorch_mlp";

export interface ErrorDetailDto {
  code: string;
  message: string;
  details: Array<Record<string, unknown>> | null;
}

export interface ErrorResponseDto {
  error: ErrorDetailDto;
}

export interface HealthResponseDto {
  status: "ok";
  service: string;
  version: string;
  active_phase: number;
  database_connected: boolean;
  total_runs: number;
  total_comparison_groups: number;
  timestamp_utc: string;
}

export interface InputShapeDto {
  channels: number;
  height: number;
  width: number;
}

export interface TaskSpecDto {
  task_id: string;
  phase: number;
  title: string;
  status: TaskStatus;
  input_shape: InputShapeDto;
  supported_engines: string[];
  description: string;
  run_count: number;
}

export interface TaskListResponseDto {
  items: TaskSpecDto[];
}

export interface SamplingConfigDto {
  seed: number;
  gallery_size: number;
  probe_size: number;
  train_ratio: number;
}

export interface FeatureConfigDto {
  feature_mode: string;
  pca_components: number;
  whiten: boolean;
  eps: number;
  effective_output_dim: number;
}

export interface TrainingConfigDto {
  engine: string;
  hidden_dim: number;
  activation: string;
  optimizer: string;
  learning_rate: number;
  weight_decay: number;
  epochs: number;
  batch_size: number;
  seed: number;
  device: string;
}

export interface RunConfigDetailDto {
  sampling: SamplingConfigDto;
  feature: FeatureConfigDto;
  training: TrainingConfigDto;
}

export interface RunProtocolDto {
  class_subject_ids: string[];
  probe_class_indices: number[];
  selected_gallery_subjects: string[];
  selected_probe_subjects: string[];
  train_sample_count: number;
  probe_sample_count: number;
  gallery_test_sample_count: number;
}

export interface EpochMetricDto {
  epoch: number;
  train_loss: number;
  train_accuracy: number;
  eval_loss: number;
  eval_accuracy: number;
}

export interface SubjectMetricDto {
  class_index: number;
  subject_id: string;
  is_probe: boolean;
  precision: number;
  recall: number;
  f1: number;
  support: number;
}

export interface RunMetricsDetailDto {
  probe_accuracy: number;
  probe_top3_accuracy: number;
  full_gallery_accuracy: number;
  macro_f1: number;
  confusion_matrix: number[][];
  per_subject_metrics: SubjectMetricDto[];
  epoch_history: EpochMetricDto[];
}

export interface RunSummaryDto {
  run_id: string;
  task_id: string;
  comparison_group_id: string | null;
  engine: string;
  dataset_source: string;
  dataset_id: string;
  seed: number;
  status: string;
  device: string;
  primary_metric_name: string;
  primary_accuracy: number;
  full_gallery_accuracy: number | null;
  macro_f1: number;
  train_duration_ms: number;
  infer_latency_ms: number;
  parameter_count: number;
  gallery_size: number;
  probe_size: number;
  feature_mode: string;
  effective_feature_dim: number;
  hidden_dim: number;
  activation: string;
  optimizer: string;
  epochs: number;
  created_at: string;
}

export interface PaginatedRunListResponseDto {
  total: number;
  limit: number;
  offset: number;
  items: RunSummaryDto[];
}

export interface RunDetailDto extends RunSummaryDto {
  artifact_dir: string;
  artifact_sha256: string;
  config: RunConfigDetailDto;
  protocol: RunProtocolDto;
  metrics: RunMetricsDetailDto;
}

export interface ComparisonDeltaDto {
  numpy_run_id: string | null;
  pytorch_run_id: string | null;
  probe_accuracy_diff_pytorch_minus_numpy: number | null;
  macro_f1_diff_pytorch_minus_numpy: number | null;
  train_speedup_numpy_over_pytorch: number | null;
  higher_accuracy_engine: string | null;
  faster_train_engine: string | null;
}

export interface ComparisonSummaryDto {
  comparison_group_id: string;
  task_id: string;
  dataset_source: string;
  dataset_id: string;
  seed: number;
  created_at: string;
  engines: string[];
  numpy_probe_accuracy: number | null;
  pytorch_probe_accuracy: number | null;
  delta: ComparisonDeltaDto;
}

export interface ComparisonGroupListResponseDto {
  total: number;
  limit: number;
  offset: number;
  items: ComparisonSummaryDto[];
}

export interface ComparisonDetailDto {
  comparison_group_id: string;
  task_id: string;
  dataset_source: string;
  dataset_id: string;
  seed: number;
  created_at: string;
  config_summary: RunConfigDetailDto;
  protocol: RunProtocolDto;
  runs: RunDetailDto[];
  delta: ComparisonDeltaDto;
}

export interface SampleFaceItemDto {
  sample_id: string;
  source: string;
  subject_id: string;
  label: string;
  image_url: string;
  preview_png_base64: string;
}

export interface SampleFaceListResponseDto {
  items: SampleFaceItemDto[];
}

export interface PredictionItemDto {
  rank: number;
  class_index: number;
  subject_id: string;
  confidence: number;
}

export interface InferenceResponseDto {
  run_id: string;
  task_id: string;
  engine: string;
  dataset_source: string;
  predicted_class_index: number;
  predicted_subject_id: string;
  confidence: number;
  latency_ms: number;
  filename: string | null;
  top_k: PredictionItemDto[];
  preprocessed_preview_png_base64: string;
}
