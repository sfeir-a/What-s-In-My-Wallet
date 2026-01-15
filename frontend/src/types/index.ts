export interface User {
  id: number;
  email: string;
  created_at: string;
}

export interface Transaction {
  id: number;
  amount: number;
  description: string | null;
  category: string | null;
  ml_category: string | null;
  date: string;
  is_pending: boolean;
}

export interface Budget {
  id: number;
  category: string;
  monthly_limit: number;
  alert_threshold: number;
}

export interface BudgetStatus extends Budget {
  spent: number;
  remaining: number;
  percentage: number;
  status: 'ok' | 'warning' | 'exceeded';
}

export interface Alert {
  type: string;
  message: string;
  timestamp: string;
  severity: 'info' | 'warning' | 'critical';
}

export interface SpendingByCategory {
  [category: string]: number;
}

export interface Forecast {
  forecast_month: string;
  predictions: {
    [category: string]: number;
  };
}

export interface Trends {
  monthly_totals: number[];
  trend: string;
  average_change: number;
  category_history: {
    [category: string]: number[];
  };
}
