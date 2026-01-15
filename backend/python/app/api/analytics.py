from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.services import forecasting_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/forecast")
async def get_spending_forecast(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get spending forecast for next month by category"""
    forecast = await forecasting_service.forecast_next_month(db, current_user.id)
    return {
        "forecast_month": "next_month",
        "predictions": forecast
    }


@router.get("/trends")
async def get_spending_trends(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get spending trends over time"""
    trends = await forecasting_service.get_spending_trends(db, current_user.id, months=6)
    return trends


@router.get("/budget_recommendations")
async def get_budget_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get recommended budget limits based on spending patterns"""
    recommendations = await forecasting_service.get_budget_recommendations(db, current_user.id)
    return {
        "recommendations": recommendations,
        "note": "Recommendations include a 10% buffer above predicted spending"
    }
