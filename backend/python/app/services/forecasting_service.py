from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List
import numpy as np
from app.services.transaction_service import get_user_transactions


def simple_moving_average(data: List[float], window: int = 3) -> float:
    """Calculate simple moving average"""
    if not data or len(data) == 0:
        return 0.0
    
    recent_data = data[-window:] if len(data) >= window else data
    return sum(recent_data) / len(recent_data)


def linear_forecast(data: List[float]) -> float:
    """Simple linear regression forecast"""
    if not data or len(data) < 2:
        return data[0] if data else 0.0
    
    n = len(data)
    x = np.arange(n)
    y = np.array(data)
    
    # Simple linear regression
    x_mean = np.mean(x)
    y_mean = np.mean(y)
    
    numerator = np.sum((x - x_mean) * (y - y_mean))
    denominator = np.sum((x - x_mean) ** 2)
    
    if denominator == 0:
        return y_mean
    
    slope = numerator / denominator
    intercept = y_mean - slope * x_mean
    
    # Forecast next period
    next_x = n
    forecast = slope * next_x + intercept
    
    return max(0, forecast)  # Ensure non-negative


async def get_monthly_spending_history(
    db: AsyncSession,
    user_id: int,
    months: int = 6
) -> Dict[str, List[float]]:
    """Get monthly spending history by category"""
    # Get transactions from the last N months
    transactions = await get_user_transactions(db, user_id, limit=10000)
    
    # Group by month and category
    monthly_data = defaultdict(lambda: defaultdict(float))
    
    for txn in transactions:
        if not txn.is_pending and txn.date:
            month_key = txn.date.strftime("%Y-%m")
            category = txn.ml_category or txn.category or "Other"
            monthly_data[month_key][category] += abs(txn.amount)
    
    # Convert to time series by category
    # Sort months
    sorted_months = sorted(monthly_data.keys(), reverse=True)[:months]
    sorted_months.reverse()  # Oldest to newest
    
    category_series = defaultdict(list)
    for month in sorted_months:
        categories_in_month = monthly_data[month]
        # Track all categories seen
        for category, amount in categories_in_month.items():
            category_series[category].append(amount)
        
        # Fill in zeros for categories not seen in this month
        for category in category_series.keys():
            if category not in categories_in_month:
                # Already has values from previous months, just continue
                pass
    
    # Ensure all series have the same length
    for category in category_series:
        while len(category_series[category]) < len(sorted_months):
            category_series[category].insert(0, 0.0)
    
    return dict(category_series)


async def forecast_next_month(
    db: AsyncSession,
    user_id: int
) -> Dict[str, float]:
    """Forecast spending for next month by category"""
    history = await get_monthly_spending_history(db, user_id, months=6)
    
    forecasts = {}
    for category, monthly_amounts in history.items():
        if len(monthly_amounts) >= 3:
            # Use linear regression for longer histories
            forecast = linear_forecast(monthly_amounts)
        else:
            # Use simple average for short histories
            forecast = simple_moving_average(monthly_amounts)
        
        forecasts[category] = round(forecast, 2)
    
    return forecasts


async def get_spending_trends(
    db: AsyncSession,
    user_id: int,
    months: int = 6
) -> Dict:
    """Get spending trends over time"""
    history = await get_monthly_spending_history(db, user_id, months)
    
    # Calculate total spending per month
    monthly_totals = []
    num_months = max(len(amounts) for amounts in history.values()) if history else 0
    
    for i in range(num_months):
        month_total = sum(
            amounts[i] if i < len(amounts) else 0
            for amounts in history.values()
        )
        monthly_totals.append(month_total)
    
    # Calculate trend
    if len(monthly_totals) >= 2:
        avg_change = (monthly_totals[-1] - monthly_totals[0]) / len(monthly_totals)
        trend = "increasing" if avg_change > 0 else "decreasing" if avg_change < 0 else "stable"
    else:
        trend = "insufficient_data"
        avg_change = 0
    
    return {
        "monthly_totals": monthly_totals,
        "trend": trend,
        "average_change": round(avg_change, 2),
        "category_history": history
    }


async def get_budget_recommendations(
    db: AsyncSession,
    user_id: int
) -> Dict[str, float]:
    """Get recommended budget limits based on spending patterns"""
    forecasts = await forecast_next_month(db, user_id)
    
    # Add 10% buffer to forecasts for recommended budgets
    recommendations = {
        category: round(forecast * 1.1, 2)
        for category, forecast in forecasts.items()
    }
    
    return recommendations
