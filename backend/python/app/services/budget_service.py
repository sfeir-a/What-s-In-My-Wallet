from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from datetime import datetime
from app.models.budget import Budget
from app.services.transaction_service import get_user_transactions


async def create_budget(
    db: AsyncSession,
    user_id: int,
    category: str,
    monthly_limit: float,
    alert_threshold: float = 0.8
) -> Budget:
    """Create a new budget"""
    budget = Budget(
        user_id=user_id,
        category=category,
        monthly_limit=monthly_limit,
        alert_threshold=alert_threshold
    )
    db.add(budget)
    await db.commit()
    await db.refresh(budget)
    return budget


async def get_user_budgets(db: AsyncSession, user_id: int) -> List[Budget]:
    """Get all budgets for a user"""
    result = await db.execute(
        select(Budget).filter(Budget.user_id == user_id)
    )
    return result.scalars().all()


async def get_budget(db: AsyncSession, budget_id: int) -> Optional[Budget]:
    """Get a specific budget"""
    result = await db.execute(
        select(Budget).filter(Budget.id == budget_id)
    )
    return result.scalar_one_or_none()


async def update_budget(
    db: AsyncSession,
    budget: Budget,
    monthly_limit: float = None,
    alert_threshold: float = None
) -> Budget:
    """Update a budget"""
    if monthly_limit is not None:
        budget.monthly_limit = monthly_limit
    if alert_threshold is not None:
        budget.alert_threshold = alert_threshold
    
    await db.commit()
    await db.refresh(budget)
    return budget


async def delete_budget(db: AsyncSession, budget: Budget):
    """Delete a budget"""
    await db.delete(budget)
    await db.commit()


async def check_budget_status(db: AsyncSession, user_id: int) -> List[dict]:
    """Check budget status and identify overspending"""
    budgets = await get_user_budgets(db, user_id)
    transactions = await get_user_transactions(db, user_id, limit=10000)
    
    # Get current month spending by category
    current_month = datetime.now().strftime("%Y-%m")
    monthly_spending = {}
    
    for txn in transactions:
        if not txn.is_pending and txn.date:
            txn_month = txn.date.strftime("%Y-%m")
            if txn_month == current_month:
                category = txn.ml_category or txn.category or "Other"
                monthly_spending[category] = monthly_spending.get(category, 0.0) + abs(txn.amount)
    
    # Check each budget
    budget_status = []
    for budget in budgets:
        spent = monthly_spending.get(budget.category, 0.0)
        percentage = (spent / budget.monthly_limit * 100) if budget.monthly_limit > 0 else 0
        
        status = "ok"
        if percentage >= 100:
            status = "exceeded"
        elif percentage >= budget.alert_threshold * 100:
            status = "warning"
        
        budget_status.append({
            "budget_id": budget.id,
            "category": budget.category,
            "limit": budget.monthly_limit,
            "spent": round(spent, 2),
            "remaining": round(budget.monthly_limit - spent, 2),
            "percentage": round(percentage, 2),
            "status": status
        })
    
    return budget_status
