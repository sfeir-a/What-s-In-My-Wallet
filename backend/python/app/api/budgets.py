from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.api.deps import get_current_user
from app.api.schemas import BudgetCreate, BudgetResponse
from app.models.user import User
from app.services import budget_service

router = APIRouter(prefix="/budgets", tags=["budgets"])


@router.post("/", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
async def create_budget(
    budget_data: BudgetCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new budget"""
    budget = await budget_service.create_budget(
        db,
        current_user.id,
        budget_data.category,
        budget_data.monthly_limit,
        budget_data.alert_threshold
    )
    return budget


@router.get("/", response_model=List[BudgetResponse])
async def get_budgets(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all budgets for current user"""
    budgets = await budget_service.get_user_budgets(db, current_user.id)
    return budgets


@router.get("/status")
async def get_budget_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get budget status with spending information"""
    status_list = await budget_service.check_budget_status(db, current_user.id)
    return {"budgets": status_list}


@router.put("/{budget_id}", response_model=BudgetResponse)
async def update_budget(
    budget_id: int,
    budget_data: BudgetCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a budget"""
    budget = await budget_service.get_budget(db, budget_id)
    if not budget or budget.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    budget = await budget_service.update_budget(
        db,
        budget,
        budget_data.monthly_limit,
        budget_data.alert_threshold
    )
    return budget


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget(
    budget_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a budget"""
    budget = await budget_service.get_budget(db, budget_id)
    if not budget or budget.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    await budget_service.delete_budget(db, budget)
