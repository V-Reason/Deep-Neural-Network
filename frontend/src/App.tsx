import {
  Activity,
  BarChart3,
  Cpu,
  Database,
  Layers,
  Moon,
  RefreshCw,
  Sparkles,
  Sun,
} from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { ApiClientError, DnnApiClient, defaultApiClient } from "./api/client";
import { ComparisonDashboardView } from "./components/ComparisonDashboardView";
import { InferencePlaygroundView } from "./components/InferencePlaygroundView";
import { OverviewTasksView } from "./components/OverviewTasksView";
import { RunsExplorerView } from "./components/RunsExplorerView";
import type {
  ComparisonDetailDto,
  ComparisonSummaryDto,
  HealthResponseDto,
  RunSummaryDto,
  SampleFaceItemDto,
  TaskSpecDto,
} from "./types/api";

export type ActiveTab = "comparison" | "playground" | "runs" | "overview";

interface AppProps {
  apiClient?: DnnApiClient;
}

export function App({ apiClient = defaultApiClient }: AppProps) {
  const [activeTab, setActiveTab] = useState<ActiveTab>("comparison");
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const [health, setHealth] = useState<HealthResponseDto | null>(null);
  const [tasks, setTasks] = useState<TaskSpecDto[]>([]);
  const [comparisons, setComparisons] = useState<ComparisonSummaryDto[]>([]);
  const [activeComparison, setActiveComparison] = useState<ComparisonDetailDto | null>(null);
  const [runs, setRuns] = useState<RunSummaryDto[]>([]);
  const [samples, setSamples] = useState<SampleFaceItemDto[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [globalError, setGlobalError] = useState<string | null>(null);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  const loadBootstrapData = useCallback(async () => {
    setLoading(true);
    setGlobalError(null);
    try {
      const [healthRes, tasksRes, cmpListRes, runsRes, samplesRes] = await Promise.all([
        apiClient.getHealth(),
        apiClient.listTasks(),
        apiClient.listComparisons({ limit: 20 }),
        apiClient.listRuns({ limit: 50 }),
        apiClient.listSamples(12),
      ]);
      setHealth(healthRes);
      setTasks(tasksRes.items);
      setComparisons(cmpListRes.items);
      setRuns(runsRes.items);
      setSamples(samplesRes.items);

      if (cmpListRes.items.length > 0) {
        const latest = await apiClient.getLatestComparison();
        setActiveComparison(latest);
      } else {
        setActiveComparison(null);
      }
    } catch (err) {
      if (err instanceof ApiClientError && err.statusCode === 404) {
        setActiveComparison(null);
      } else {
        setGlobalError(
          err instanceof Error
            ? err.message
            : "无法连接 FastAPI 后端服务，请确认已启动 `uv run dnn serve`。",
        );
      }
    } finally {
      setLoading(false);
    }
  }, [apiClient]);

  useEffect(() => {
    void loadBootstrapData();
  }, [loadBootstrapData]);

  const handleSelectComparisonGroup = async (groupId: string) => {
    try {
      const detail = await apiClient.getComparisonDetail(groupId);
      setActiveComparison(detail);
    } catch (err) {
      setGlobalError(err instanceof Error ? err.message : "加载对比组详情失败");
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand-group">
            <div className="brand-mark">
              <Cpu size={20} />
            </div>
            <div>
              <h1 className="brand-title">Deep Neural Network Studio</h1>
              <p className="brand-subtitle">
                浅层人脸识别双引擎对照 (NumPy Handcrafted vs PyTorch) &amp; 统一视觉实验平台
              </p>
            </div>
          </div>

          <nav className="nav-tabs" aria-label="主工作区导航">
            <button
              type="button"
              className={`nav-tab ${activeTab === "comparison" ? "active" : ""}`}
              onClick={() => setActiveTab("comparison")}
            >
              <BarChart3 size={15} />
              双引擎对照看板
            </button>
            <button
              type="button"
              className={`nav-tab ${activeTab === "playground" ? "active" : ""}`}
              onClick={() => setActiveTab("playground")}
            >
              <Sparkles size={15} />
              实时推理实验室
            </button>
            <button
              type="button"
              className={`nav-tab ${activeTab === "runs" ? "active" : ""}`}
              onClick={() => setActiveTab("runs")}
            >
              <Database size={15} />
              实验历史台账
            </button>
            <button
              type="button"
              className={`nav-tab ${activeTab === "overview" ? "active" : ""}`}
              onClick={() => setActiveTab("overview")}
            >
              <Layers size={15} />
              总览与扩展架构
            </button>
          </nav>

          <div className="toolbar-actions">
            <span className={`badge ${health?.database_connected ? "badge-ok" : "badge-planned"}`}>
              <Activity size={13} />
              {health
                ? `SQLite 在线 · ${health.total_runs} Runs`
                : loading
                  ? "连接中..."
                  : "后端离线"}
            </span>
            <button
              type="button"
              className="btn"
              onClick={() => setTheme((t) => (t === "dark" ? "light" : "dark"))}
              title="切换深色科研风 / 浅色报告截图风"
            >
              {theme === "dark" ? <Sun size={15} /> : <Moon size={15} />}
              {theme === "dark" ? "浅色报告态" : "深色实验室"}
            </button>
            <button
              type="button"
              className="btn"
              onClick={() => void loadBootstrapData()}
              title="刷新实验数据"
            >
              <RefreshCw size={15} />
            </button>
          </div>
        </div>
      </header>

      <main className="main-container">
        {globalError && (
          <div className="alert-error" role="alert">
            <strong>后端服务连接提示：</strong> {globalError}
          </div>
        )}

        {activeTab === "comparison" && (
          <ComparisonDashboardView
            groups={comparisons}
            activeComparison={activeComparison}
            loading={loading}
            onSelectGroup={(gid) => void handleSelectComparisonGroup(gid)}
            onRefresh={() => void loadBootstrapData()}
          />
        )}

        {activeTab === "playground" && (
          <InferencePlaygroundView apiClient={apiClient} samples={samples} runs={runs} />
        )}

        {activeTab === "runs" && <RunsExplorerView apiClient={apiClient} />}

        {activeTab === "overview" && (
          <OverviewTasksView
            health={health}
            tasks={tasks}
            onNavigate={(tab) => setActiveTab(tab)}
          />
        )}
      </main>
    </div>
  );
}
