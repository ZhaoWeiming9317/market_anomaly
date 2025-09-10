import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface ChartDataPoint {
  date: string;
  close: number;
  volume: number;
}

interface StockChartProps {
  data?: ChartDataPoint[];
  title?: string;
}

const StockChart: React.FC<StockChartProps> = ({ data, title = "股价走势" }) => {
  if (!data || data.length === 0) {
    return (
      <div style={{ 
        height: 300, 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        background: '#fafafa',
        border: '1px dashed #d9d9d9'
      }}>
        <div style={{ textAlign: 'center', color: '#999' }}>
          <div style={{ fontSize: 16, marginBottom: 8 }}>📈</div>
          <div>暂无图表数据</div>
        </div>
      </div>
    );
  }

  // 格式化数据
  const chartData = data.map((item, index) => ({
    date: item.date || `Day ${index + 1}`,
    price: typeof item.close === 'number' ? Number(item.close.toFixed(2)) : null,
    volume: typeof item.volume === 'number' ? Number(item.volume) : null
  })).filter(item => item.price !== null);

  return (
    <div style={{ width: '100%', height: 300 }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart
          data={chartData}
          margin={{
            top: 20,
            right: 30,
            left: 20,
            bottom: 20,
          }}
        >
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="date" 
            tick={{ fontSize: 12 }}
            interval="preserveStartEnd"
          />
          <YAxis 
            tick={{ fontSize: 12 }}
            domain={['dataMin - 5', 'dataMax + 5']}
          />
          <Tooltip
            formatter={(value, name) => [
              typeof value === 'number' ? `$${value.toFixed(2)}` : value,
              name === 'price' ? '收盘价' : name
            ]}
            labelFormatter={(label) => `日期: ${label}`}
          />
          <Legend />
          <Line 
            type="monotone" 
            dataKey="price" 
            stroke="#1890ff" 
            strokeWidth={2}
            dot={{ r: 3 }}
            name="收盘价"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export default StockChart;
