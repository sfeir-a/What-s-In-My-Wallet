from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.models.transaction import Transaction
from app.models.account import Account
from app.ml.categorizer import get_categorizer


async def get_user_transactions(
    db: AsyncSession,
    user_id: int,
    limit: int = 100,
    skip: int = 0
) -> List[Transaction]:
    """Get transactions for a user"""
    from app.models.plaid_item import PlaidItem
    
    # Get user's accounts first with proper join
    result = await db.execute(
        select(Account)
        .join(PlaidItem, Account.plaid_item_id == PlaidItem.id)
        .filter(PlaidItem.user_id == user_id)
    )
    account_ids = [acc.id for acc in result.scalars().all()]
    
    if not account_ids:
        return []
    
    # Get transactions for those accounts
    result = await db.execute(
        select(Transaction)
        .filter(Transaction.account_id.in_(account_ids))
        .order_by(Transaction.date.desc())
        .limit(limit)
        .offset(skip)
    )
    return result.scalars().all()


async def categorize_transaction(db: AsyncSession, transaction: Transaction):
    """Categorize a single transaction using ML"""
    categorizer = get_categorizer()
    
    if transaction.description:
        ml_category = categorizer.categorize(transaction.description)
        transaction.ml_category = ml_category
        await db.commit()
        await db.refresh(transaction)
    
    return transaction


async def categorize_all_transactions(db: AsyncSession, user_id: int) -> int:
    """Categorize all uncategorized transactions for a user"""
    # Get all user transactions
    transactions = await get_user_transactions(db, user_id, limit=10000)
    
    categorizer = get_categorizer()
    categorized_count = 0
    
    # Batch categorize
    descriptions = []
    txns_to_update = []
    
    for txn in transactions:
        if not txn.ml_category and txn.description:
            descriptions.append(txn.description)
            txns_to_update.append(txn)
    
    if descriptions:
        categories = categorizer.categorize_batch(descriptions)
        
        for txn, category in zip(txns_to_update, categories):
            txn.ml_category = category
            categorized_count += 1
        
        await db.commit()
    
    return categorized_count


async def get_spending_by_category(db: AsyncSession, user_id: int) -> dict:
    """Get total spending grouped by category"""
    transactions = await get_user_transactions(db, user_id, limit=10000)
    
    category_totals = {}
    for txn in transactions:
        if not txn.is_pending:
            category = txn.ml_category or txn.category or "Other"
            category_totals[category] = category_totals.get(category, 0.0) + abs(txn.amount)
    
    return category_totals
