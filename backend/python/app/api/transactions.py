from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.api.deps import get_current_user
from app.api.schemas import TransactionResponse
from app.models.user import User
from app.services import transaction_service

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("/", response_model=List[TransactionResponse])
async def get_transactions(
    limit: int = Query(100, ge=1, le=1000),
    skip: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's transactions"""
    transactions = await transaction_service.get_user_transactions(
        db, current_user.id, limit, skip
    )
    return transactions


@router.post("/categorize")
async def categorize_all(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Categorize all uncategorized transactions using ML"""
    count = await transaction_service.categorize_all_transactions(db, current_user.id)
    return {
        "success": True,
        "categorized_count": count
    }


@router.get("/spending_by_category")
async def get_spending_by_category(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get spending totals grouped by category"""
    spending = await transaction_service.get_spending_by_category(db, current_user.id)
    return spending
