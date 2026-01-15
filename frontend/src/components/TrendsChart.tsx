import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Trends } from '../types';

interface TrendsChartProps {
  trends: Trends;
}

export const TrendsChart: React.FC<TrendsChartProps> = ({ trends }) => {
  const months = ['6 mo ago', '5 mo ago', '4 mo ago', '3 mo ago', '2 mo ago', 'Last mo'];
  
  const data = trends.monthly_totals.map((total, index) => ({
    month: months[index] || `Month ${index + 1}`,
    total: total,
  }));

  if (data.length === 0) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-400">
        No trend data available
      </div>
    );
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="month" />
        <YAxis />
        <Tooltip formatter={(value: number) => `$${value.toFixed(2)}`} />
        <Legend />
        <Line type="monotone" dataKey="total" stroke="#0ea5e9" strokeWidth={2} name="Total Spending" />
      </LineChart>
    </ResponsiveContainer>
  );
};
