import { useQuery } from "@tanstack/react-query";
import {
  LineChart,
  Line,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell
} from "recharts";
import { ErrorBoundary } from "./ErrorBoundary";

// 景氣燈號對應規則
const getSignalColor = (value: number): string => {
  if (value >= 38) return "#f44336"; // 紅燈
  if (value >= 32) return "#ff9800"; // 黃紅燈
  if (value >= 23) return "#4caf50"; // 綠燈
  if (value >= 17) return "#29b6f6"; // 黃藍燈
  return "#1565c0"; // 藍燈
};

const getSignalLabel = (value: number): string => {
  if (value >= 38) return "紅燈";
  if (value >= 32) return "黃紅燈";
  if (value >= 23) return "綠燈";
  if (value >= 17) return "黃藍燈";
  return "藍燈";
};

const fetchIndicatorData = async (id: string, startDate?: string) => {
  const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
  const params = startDate ? `?start_date=${startDate}` : "";
  const res = await fetch(`${apiUrl}/api/indicators/${id}/data${params}`);
  if (!res.ok) {
    throw new Error(`Failed to fetch data for ${id}`);
  }
  return res.json();
};

interface IndicatorChartProps {
  indicatorId: string;
  title: string;
  color: string;
  isDualAxis?: boolean;
  startDate?: string; // 新增：從 App.tsx 傳入的時間範圍起始日
}

// 景氣信號燈專用散點圖
const MonitoringSignalChart = ({ data, title }: { data: { date: string; value: number }[]; title: string }) => {
  const chartData = data.map(d => ({ ...d, fill: getSignalColor(d.value) }));

  const CustomDot = (props: { cx?: number; cy?: number; payload?: { value: number } }) => {
    const { cx, cy, payload } = props;
    if (!cx || !cy || !payload) return null;
    return <circle cx={cx} cy={cy} r={8} fill={getSignalColor(payload.value)} stroke="#fff" strokeWidth={1.5} />;
  };

  const CustomTooltip = ({ active, payload }: { active?: boolean; payload?: { payload: { date: string; value: number } }[] }) => {
    if (!active || !payload?.length) return null;
    const { date, value } = payload[0].payload;
    return (
      <div style={{ background: "var(--card-bg)", border: "1px solid var(--border-color)", padding: "8px 12px", borderRadius: 8 }}>
        <p style={{ margin: 0, color: "var(--text-secondary)", fontSize: 12 }}>{date}</p>
        <p style={{ margin: "4px 0 0", color: getSignalColor(value), fontWeight: 700 }}>
          {value} 分 — {getSignalLabel(value)}
        </p>
      </div>
    );
  };

  return (
    <div className="card">
      <h3 style={{ marginTop: 0, color: "var(--text-primary)" }}>{title}</h3>
      <div style={{ display: "flex", gap: "8px", marginBottom: 12, flexWrap: "wrap" }}>
        {[["#f44336","紅燈 38~45"],["#ff9800","黃紅燈 32~37"],["#4caf50","綠燈 23~31"],["#29b6f6","黃藍燈 17~22"],["#1565c0","藍燈 9~16"]].map(([c, l]) => (
          <span key={l} style={{ display: "flex", alignItems: "center", gap: 4, fontSize: 11, color: "var(--text-secondary)" }}>
            <span style={{ width: 10, height: 10, borderRadius: "50%", background: c, display: "inline-block" }} />{l}
          </span>
        ))}
      </div>
      <div style={{ height: 280, width: "100%" }}>
        <ResponsiveContainer>
          <ScatterChart margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
            <XAxis dataKey="date" stroke="var(--text-secondary)" tick={{ fontSize: 11 }} />
            <YAxis domain={[9, 45]} stroke="var(--text-secondary)" tick={{ fontSize: 11 }} />
            <Tooltip content={<CustomTooltip />} />
            <Scatter data={chartData} shape={<CustomDot />}>
              {chartData.map((entry, index) => (
                <Cell key={index} fill={entry.fill} />
              ))}
            </Scatter>
          </ScatterChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

const ChartContent = ({ indicatorId, title, color, isDualAxis, startDate }: IndicatorChartProps) => {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["indicator", indicatorId, startDate],
    queryFn: () => fetchIndicatorData(indicatorId, startDate)
  });

  if (isLoading) return <div className="skeleton"></div>;
  if (isError) throw new Error("API Fetch Error");

  // 景氣信號燈使用專屬元件
  if (indicatorId === "MONITORING_INDICATOR") {
    return <MonitoringSignalChart data={data?.data ?? []} title={title} />;
  }

  return (
    <div className="card">
      <h3 style={{ marginTop: 0, color: "var(--text-primary)" }}>{title}</h3>
      <div style={{ height: 300, width: "100%" }}>
        <ResponsiveContainer>
          <LineChart data={data?.data} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
            <XAxis dataKey="date" stroke="var(--text-secondary)" tick={{ fontSize: 12 }} />
            <YAxis yAxisId="left" stroke="var(--text-secondary)" tick={{ fontSize: 12 }} />
            {isDualAxis && (
              <YAxis yAxisId="right" orientation="right" stroke="var(--accent-color)" tick={{ fontSize: 12 }} />
            )}
            <Tooltip
              contentStyle={{ backgroundColor: "var(--card-bg)", borderColor: "var(--border-color)", color: "var(--text-primary)" }}
              itemStyle={{ color: "var(--text-primary)" }}
            />
            <Legend wrapperStyle={{ color: "var(--text-secondary)" }} />
            <Line
              yAxisId="left"
              type="monotone"
              dataKey="value"
              name={data?.indicator?.name || title}
              stroke={color}
              activeDot={{ r: 8 }}
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export const IndicatorChart = (props: IndicatorChartProps) => {
  return (
    <ErrorBoundary fallbackMessage={`[${props.title}] 資料載入失敗，請檢查網路連線或 API。`}>
      <ChartContent {...props} />
    </ErrorBoundary>
  );
};
