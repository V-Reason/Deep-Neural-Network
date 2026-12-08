import { Moon, RefreshCw, Sun } from "lucide-react";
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
  const [theme, setTheme] = useState<"light" | "dark">("light");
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
            : "后端未连接，请先运行 `uv run dnn serve`。",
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
      setGlobalError(err instanceof Error ? err.message : "加载对比组失败");
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div style={{ display: "flex", alignItems: "center", gap: "1.5rem" }}>
            <h1 className="brand-title">DNN Studio</h1>
            <nav className="nav-tabs" aria-label="主导航">
              <button
                type="button"
                className={`nav-tab ${activeTab === "comparison" ? "active" : ""}`}
                onClick={() => setActiveTab("comparison")}
              >
                对照
              </button>
              <button
                type="button"
                className={`nav-tab ${activeTab === "playground" ? "active" : ""}`}
                onClick={() => setActiveTab("playground")}
              >
                推理
              </button>
              <button
                type="button"
                className={`nav-tab ${activeTab === "runs" ? "active" : ""}`}
                onClick={() => setActiveTab("runs")}
              >
                记录
              </button>
              <button
                type="button"
                className={`nav-tab ${activeTab === "overview" ? "active" : ""}`}
                onClick={() => setActiveTab("overview")}
              >
                概览
              </button>
            </nav>
          </div>

          <div className="toolbar-actions">
            <span className="status-pill tabular">
              <span
                className="dot"
                style={{
                  background: health?.database_connected
                    ? "var(--status-ok)"
                    : loading
                      ? "var(--text-muted)"
                      : "var(--status-err)",
                }}
              />
              {health
                ? `在线 · ${health.total_runs} Runs`
                : loading
                  ? "连接中"
                  : "离线"}
            </span>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={() => setTheme((t) => (t === "light" ? "dark" : "light"))}
              title="切换主题"
            >
              {theme === "light" ? <Moon size={14} /> : <Sun size={14} />}
              {theme === "light" ? "深色" : "浅色"}
            </button>
            <button
              type="button"
              className="btn btn-ghost"
              onClick={() => void loadBootstrapData()}
              title="刷新数据"
              aria-label="刷新数据"
            >
              <RefreshCw size={14} />
            </button>
          </div>
        </div>
      </header>

      <main className="main-container">
        {globalError && (
          <div className="alert-error" role="alert">
            {globalError}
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
