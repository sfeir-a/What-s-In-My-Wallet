import React from 'react';
import { BudgetStatus } from '../types';

interface BudgetCardProps {
  budget: BudgetStatus;
}

export const BudgetCard: React.FC<BudgetCardProps> = ({ budget }) => {
  const statusColors = {
    ok: 'bg-green-100 border-green-500 text-green-900',
    warning: 'bg-yellow-100 border-yellow-500 text-yellow-900',
    exceeded: 'bg-red-100 border-red-500 text-red-900',
  };

  const progressColors = {
    ok: 'bg-green-500',
    warning: 'bg-yellow-500',
    exceeded: 'bg-red-500',
  };

  return (
    <div className={`border-l-4 p-4 rounded-lg ${statusColors[budget.status]}`}>
      <div className="flex justify-between items-start mb-2">
        <h3 className="font-semibold text-lg">{budget.category}</h3>
        <span className="text-sm font-medium">
          ${budget.spent.toFixed(2)} / ${budget.monthly_limit.toFixed(2)}
        </span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
        <div
          className={`h-2 rounded-full ${progressColors[budget.status]}`}
          style={{ width: `${Math.min(budget.percentage, 100)}%` }}
        />
      </div>
      <div className="flex justify-between text-sm">
        <span>{budget.percentage.toFixed(0)}% used</span>
        <span className="font-medium">
          {budget.remaining >= 0 ? `$${budget.remaining.toFixed(2)} left` : 'Over budget'}
        </span>
      </div>
    </div>
  );
};
