from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.models.plaid_item import PlaidItem
from app.models.account import Account
from app.models.transaction import Transaction
from app.plaid import client as plaid_client
from datetime import datetime


async def create_plaid_item(
    db: AsyncSession,
    user_id: int,
    access_token: str,
    item_id: str,
    institution_name: str = None
) -> PlaidItem:
    """Create a new Plaid item"""
    plaid_item = PlaidItem(
        user_id=user_id,
        access_token=access_token,
        item_id=item_id,
        institution_name=institution_name
    )
    db.add(plaid_item)
    await db.commit()
    await db.refresh(plaid_item)
    return plaid_item


async def get_user_plaid_items(db: AsyncSession, user_id: int) -> List[PlaidItem]:
    """Get all Plaid items for a user"""
    result = await db.execute(
        select(PlaidItem).filter(PlaidItem.user_id == user_id)
    )
    return result.scalars().all()


async def sync_accounts(db: AsyncSession, plaid_item: PlaidItem) -> List[Account]:
    """Sync accounts from Plaid"""
    accounts_data = await plaid_client.get_accounts(plaid_item.access_token)
    
    synced_accounts = []
    for acc_data in accounts_data:
        # Check if account already exists
        result = await db.execute(
            select(Account).filter(Account.account_id == acc_data["account_id"])
        )
        account = result.scalar_one_or_none()
        
        if account:
            # Update existing account
            account.balance = acc_data["balance"]
        else:
            # Create new account
            account = Account(
                plaid_item_id=plaid_item.id,
                account_id=acc_data["account_id"],
                name=acc_data["name"],
                type=acc_data["type"],
                balance=acc_data["balance"]
            )
            db.add(account)
        
        synced_accounts.append(account)
    
    await db.commit()
    return synced_accounts


async def sync_transactions(db: AsyncSession, plaid_item: PlaidItem) -> int:
    """Sync transactions from Plaid"""
    from app.ml.categorizer import get_categorizer
    
    cursor = None
    total_synced = 0
    categorizer = get_categorizer()
    
    while True:
        sync_result = await plaid_client.sync_transactions(
            plaid_item.access_token,
            cursor
        )
        
        # Get account mappings
        for txn_data in sync_result["transactions"]:
            # Find the account in our database
            result = await db.execute(
                select(Account).filter(Account.account_id == txn_data["account_id"])
            )
            account = result.scalar_one_or_none()
            
            if not account:
                continue
            
            # Check if transaction already exists
            result = await db.execute(
                select(Transaction).filter(
                    Transaction.plaid_transaction_id == txn_data["transaction_id"]
                )
            )
            transaction = result.scalar_one_or_none()
            
            # Automatically categorize using ML
            ml_category = None
            if txn_data["name"]:
                ml_category = categorizer.categorize(txn_data["name"])
            
            if transaction:
                # Update existing transaction
                transaction.amount = txn_data["amount"]
                transaction.is_pending = txn_data["pending"]
                if ml_category and not transaction.ml_category:
                    transaction.ml_category = ml_category
            else:
                # Create new transaction with ML category
                transaction = Transaction(
                    account_id=account.id,
                    plaid_transaction_id=txn_data["transaction_id"],
                    amount=txn_data["amount"],
                    description=txn_data["name"],
                    category=txn_data["category"],
                    ml_category=ml_category,
                    date=datetime.strptime(txn_data["date"], "%Y-%m-%d").date(),
                    is_pending=txn_data["pending"]
                )
                db.add(transaction)
                total_synced += 1
        
        await db.commit()
        
        if not sync_result["has_more"]:
            break
        
        cursor = sync_result["next_cursor"]
    
    return total_synced
