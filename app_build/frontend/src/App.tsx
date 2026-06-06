import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { IndicatorChart } from './components/IndicatorChart';

interface Indicator {
  id: string;
  name: string;
}

const fetchIndicators = async (): Promise<Indicator[]> => {
  const apiUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
  const res = await fetch(`${apiUrl}/api/indicators`);
  if (!res.ok) {
    throw new Error('Failed to fetch indicators list');
  }
  return res.json();
};

const TIME_RANGES = [
  { label: '3M', months: 3 },
  { label: '6M', months: 6 },
  { label: '1Y', months: 12 },
  { label: '3Y', months: 36 },
];

const getStartDate = (months: number): string => {
  const d = new Date();
  d.setMonth(d.getMonth() - months);
  return d.toISOString().split('T')[0];
};

function App() {
  const [selectedRange, setSelectedRange] = useState<number>(12); // 預設 1Y

  const { data: indicators, isLoading, isError } = useQuery({
    queryKey: ['indicators'],
    queryFn: fetchIndicators
  });

  const startDate = getStartDate(selectedRange);

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <h1>台股長線資產配置看板</h1>
        <p style={{ color: "var(--text-secondary)" }}>掌握總經指標與市場情緒，進行長期穩健投資。</p>

        {/* 統一時間選擇器 */}
        <div className="time-range-selector">
          {TIME_RANGES.map(({ label, months }) => (
            <button
              key={label}
              className={`time-range-btn${selectedRange === months ? ' active' : ''}`}
              onClick={() => setSelectedRange(months)}
            >
              {label}
            </button>
          ))}
        </div>
      </header>

      <main className="chart-grid">
        {isLoading && (
          <>
            <div className="skeleton"></div>
            <div className="skeleton"></div>
          </>
        )}

        {isError && (
          <div className="card error-boundary" style={{ gridColumn: '1 / -1' }}>
            <h3>無法載入指標清單，請檢查後端 API。</h3>
          </div>
        )}

        {indicators?.map((indicator, index) => {
          const colors = ['#00b0ff', '#ffea00', '#00e676', '#ff4081', '#7c4dff', '#ff9100', '#18ffff', '#b2ff59'];
          return (
            <IndicatorChart
              key={indicator.id}
              indicatorId={indicator.id}
              title={indicator.name}
              color={colors[index % colors.length]}
              isDualAxis={indicator.id === 'HY_SPREAD' || indicator.id === 'MARGIN_RATIO'}
              startDate={startDate}
            />
          );
        })}
      </main>
    </div>
  );
}

export default App;
