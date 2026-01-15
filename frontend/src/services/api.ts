import { User, Transaction, Budget, BudgetStatus, SpendingByCategory, Forecast, Trends } from '../types';

const API_BASE_URL = 'http://localhost:8000';

class ApiService {
  private token: string | null = null;

  setToken(token: string) {
    this.token = token;
    localStorage.setItem('token', token);
  }

  getToken(): string | null {
    if (!this.token) {
      this.token = localStorage.getItem('token');
    }
    return this.token;
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem('token');
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const token = this.getToken();
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      if (response.status === 401) {
        this.clearToken();
        window.location.href = '/login';
      }
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || 'Request failed');
    }

    return response.json();
  }

  // Auth
  async register(email: string, password: string): Promise<User> {
    return this.request<User>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
  }

  async login(email: string, password: string): Promise<{ access_token: string; token_type: string }> {
    return this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
  }

  async getCurrentUser(): Promise<User> {
    return this.request<User>('/auth/me');
  }

  // Plaid
  async createLinkToken(): Promise<{ link_token: string; expiration: string }> {
    return this.request('/plaid/create_link_token', { method: 'POST' });
  }

  async exchangePublicToken(publicToken: string, institutionName?: string): Promise<any> {
    return this.request('/plaid/exchange_public_token', {
      method: 'POST',
      body: JSON.stringify({ public_token: publicToken, institution_name: institutionName }),
    });
  }

  async syncPlaid(): Promise<any> {
    return this.request('/plaid/sync', { method: 'POST' });
  }

  // Transactions
  async getTransactions(limit: number = 100, skip: number = 0): Promise<Transaction[]> {
    return this.request<Transaction[]>(`/transactions/?limit=${limit}&skip=${skip}`);
  }

  async categorizeTransactions(): Promise<{ success: boolean; categorized_count: number }> {
    return this.request('/transactions/categorize', { method: 'POST' });
  }

  async getSpendingByCategory(): Promise<SpendingByCategory> {
    return this.request<SpendingByCategory>('/transactions/spending_by_category');
  }

  // Budgets
  async getBudgets(): Promise<Budget[]> {
    return this.request<Budget[]>('/budgets/');
  }

  async getBudgetStatus(): Promise<{ budgets: BudgetStatus[] }> {
    return this.request('/budgets/status');
  }

  async createBudget(category: string, monthlyLimit: number, alertThreshold: number = 0.8): Promise<Budget> {
    return this.request<Budget>('/budgets/', {
      method: 'POST',
      body: JSON.stringify({
        category,
        monthly_limit: monthlyLimit,
        alert_threshold: alertThreshold,
      }),
    });
  }

  // Analytics
  async getForecast(): Promise<Forecast> {
    return this.request<Forecast>('/analytics/forecast');
  }

  async getTrends(): Promise<Trends> {
    return this.request<Trends>('/analytics/trends');
  }

  async getBudgetRecommendations(): Promise<{ recommendations: { [category: string]: number } }> {
    return this.request('/analytics/budget_recommendations');
  }
}

export const api = new ApiService();
