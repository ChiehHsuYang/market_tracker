import React from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';
import './Dashboard.css';

// Error Boundary Component
class ErrorBoundary extends React.Component<{children: React.ReactNode}, {hasError: boolean}> {
  constructor(props: any) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return <div className="error-card">資料載入失敗，請重試 (Error Boundary Caught Exception)</div>;
    }
    return this.props.children;
  }
}

interface DataPoint {
  date: string;
  taiex?: number;
  bondSpread?: number;
}

const fetchIndicators = async (): Promise<DataPoint[]> => {
  // Mock data fetching since the backend DB might be empty
  // In a real scenario, this would fetch from /api/indicators/TAIEX/data
  return new Promise((resolve) => {
    setTimeout(() => {
        resolve([
            { date: '2023-01', taiex: 14000, bondSpread: 4.5 },
            { date: '2023-02', taiex: 14500, bondSpread: 4.2 },
            { date: '2023-03', taiex: 15000, bondSpread: 4.0 },
            { date: '2023-04', taiex: 15500, bondSpread: 3.8 },
            { date: '2023-05', taiex: 16000, bondSpread: 3.5 },
            { date: '2023-06', taiex: 16200, bondSpread: 3.6 },
            { date: '2023-07', taiex: 16800, bondSpread: 3.2 },
            { date: '2023-08', taiex: 16500, bondSpread: 3.4 },
            { date: '2023-09', taiex: 16300, bondSpread: 3.8 },
        ]);
    }, 1500); // Simulate network delay for Skeleton
  });
};

const Dashboard = () => {
  const { data, isLoading: loading, error } = useQuery<DataPoint[], Error>({
    queryKey: ['indicators'],
    queryFn: fetchIndicators,
    retry: 3,
  });

  if (error) {
    return <div className="error-card">資料載入失敗，請重試: {error.message}</div>;
  }

  return (
    <div className="dashboard-container">
      <h1 className="dashboard-title">台股長線資產配置與總經指標</h1>
      <div className="chart-wrapper">
        {loading ? (
          <div className="skeleton-loader">
             <div className="spinner"></div>
             <p>載入中...</p>
          </div>
        ) : (
          <ErrorBoundary>
            <ResponsiveContainer width="100%" height={400}>
              <LineChart data={data} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis dataKey="date" stroke="#e0e0e0" />
                <YAxis yAxisId="left" stroke="#8884d8" domain={['auto', 'auto']} />
                <YAxis yAxisId="right" orientation="right" stroke="#82ca9d" domain={[0, 6]} />
                <Tooltip contentStyle={{ backgroundColor: '#1e1e1e', borderColor: '#333' }} />
                <Legend />
                <Line yAxisId="left" type="monotone" dataKey="taiex" name="台股大盤" stroke="#8884d8" strokeWidth={3} dot={{r: 4}} activeDot={{ r: 8 }} />
                <Line yAxisId="right" type="monotone" dataKey="bondSpread" name="高收益債利差 (%)" stroke="#82ca9d" strokeWidth={3} dot={{r: 4}} />
              </LineChart>
            </ResponsiveContainer>
          </ErrorBoundary>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
