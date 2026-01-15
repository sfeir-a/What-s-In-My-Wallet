from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.plaid import client as plaid_client
from app.services import plaid_service

router = APIRouter(prefix="/plaid", tags=["plaid"])


class LinkTokenResponse(BaseModel):
    link_token: str
    expiration: str
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PublicTokenExchange(BaseModel):
    public_token: str
    institution_name: str = None


@router.post("/create_link_token", response_model=LinkTokenResponse)
async def create_link_token(
    current_user: User = Depends(get_current_user)
):
    """Create a Plaid Link token for connecting bank accounts"""
    try:
        result = await plaid_client.create_link_token(current_user.id)
        return result
    except Exception as e:
        import traceback
        print(f"Plaid Link Token Error: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Failed to create link token: {str(e)}")


@router.post("/exchange_public_token")
async def exchange_public_token(
    data: PublicTokenExchange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Exchange public token for access token and save Plaid item"""
    try:
        # Exchange token
        exchange_result = await plaid_client.exchange_public_token(data.public_token)
        
        # Save Plaid item
        plaid_item = await plaid_service.create_plaid_item(
            db,
            current_user.id,
            exchange_result["access_token"],
            exchange_result["item_id"],
            data.institution_name
        )
        
        # Sync accounts
        accounts = await plaid_service.sync_accounts(db, plaid_item)
        
        # Sync transactions
        try:
            transactions_count = await plaid_service.sync_transactions(db, plaid_item)
        except Exception as txn_error:
            print(f"Transaction sync error: {str(txn_error)}")
            import traceback
            traceback.print_exc()
            # Continue even if transaction sync fails
            transactions_count = 0
        
        return {
            "success": True,
            "item_id": plaid_item.item_id,
            "accounts_synced": len(accounts),
            "transactions_synced": transactions_count
        }
    except Exception as e:
        import traceback
        print(f"Exchange token error: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to exchange token: {str(e)}")


@router.post("/sync")
async def sync_all(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Sync all accounts and transactions for current user"""
    try:
        plaid_items = await plaid_service.get_user_plaid_items(db, current_user.id)
        
        total_transactions = 0
        for item in plaid_items:
            await plaid_service.sync_accounts(db, item)
            count = await plaid_service.sync_transactions(db, item)
            total_transactions += count
        
        return {
            "success": True,
            "items_synced": len(plaid_items),
            "transactions_synced": total_transactions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sync failed: {str(e)}")
