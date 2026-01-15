from plaid.api import plaid_api
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
from plaid.model.transactions_sync_request import TransactionsSyncRequest
from plaid.model.accounts_get_request import AccountsGetRequest
from plaid.model.products import Products
from plaid.model.country_code import CountryCode
from plaid import ApiClient, Configuration
from app.config import get_settings
from functools import lru_cache

settings = get_settings()


@lru_cache()
def get_plaid_client():
    """Create and return Plaid API client"""
    # Debug: Print config values
    print(f"Plaid Client ID: {settings.plaid_client_id[:10] if settings.plaid_client_id else 'EMPTY'}...")
    print(f"Plaid Secret: {settings.plaid_secret[:10] if settings.plaid_secret else 'EMPTY'}...")
    print(f"Plaid Env: {settings.plaid_env}")
    
    if not settings.plaid_client_id or not settings.plaid_secret:
        raise ValueError("Plaid credentials are not configured. Please set PLAID_CLIENT_ID and PLAID_SECRET in .env file")
    
    configuration = Configuration(
        host=get_plaid_environment(),
        api_key={
            'clientId': settings.plaid_client_id,
            'secret': settings.plaid_secret,
        }
    )
    
    api_client = ApiClient(configuration)
    return plaid_api.PlaidApi(api_client)


def get_plaid_environment():
    """Get Plaid environment URL based on config"""
    env_map = {
        'sandbox': 'https://sandbox.plaid.com',
        'development': 'https://development.plaid.com',
        'production': 'https://production.plaid.com'
    }
    return env_map.get(settings.plaid_env, 'https://sandbox.plaid.com')


async def create_link_token(user_id: int) -> dict:
    """Create a Plaid Link token for user authentication"""
    client = get_plaid_client()
    
    request = LinkTokenCreateRequest(
        user=LinkTokenCreateRequestUser(client_user_id=str(user_id)),
        client_name="WhatsInMyWallet",
        products=[Products("transactions")],
        country_codes=[CountryCode("US")],
        language="en",
    )
    
    response = client.link_token_create(request)
    return {
        "link_token": response.link_token,
        "expiration": response.expiration.isoformat() if hasattr(response.expiration, 'isoformat') else str(response.expiration)
    }


async def exchange_public_token(public_token: str) -> dict:
    """Exchange public token for access token"""
    client = get_plaid_client()
    
    request = ItemPublicTokenExchangeRequest(public_token=public_token)
    response = client.item_public_token_exchange(request)
    
    return {
        "access_token": response.access_token,
        "item_id": response.item_id
    }


async def get_accounts(access_token: str) -> list:
    """Get accounts for a Plaid item"""
    client = get_plaid_client()
    
    request = AccountsGetRequest(access_token=access_token)
    response = client.accounts_get(request)
    
    return [
        {
            "account_id": account.account_id,
            "name": account.name,
            "type": str(account.type.value) if hasattr(account.type, 'value') else str(account.type),
            "subtype": str(account.subtype.value) if hasattr(account.subtype, 'value') else str(account.subtype) if account.subtype else None,
            "balance": account.balances.current
        }
        for account in response.accounts
    ]


async def sync_transactions(access_token: str, cursor: str = None) -> dict:
    """Sync transactions using Plaid Transactions Sync API"""
    client = get_plaid_client()
    
    # Build request - only include cursor if it's not None
    request_params = {"access_token": access_token}
    if cursor is not None:
        request_params["cursor"] = cursor
    
    request = TransactionsSyncRequest(**request_params)
    response = client.transactions_sync(request)
    
    transactions = []
    for txn in response.added:
        # Convert date to string if it's a date object
        date_str = txn.date.strftime("%Y-%m-%d") if hasattr(txn.date, 'strftime') else str(txn.date)
        
        transactions.append({
            "transaction_id": txn.transaction_id,
            "account_id": txn.account_id,
            "amount": txn.amount,
            "date": date_str,
            "name": txn.name,
            "merchant_name": txn.merchant_name if txn.merchant_name else txn.name,
            "category": txn.category[0] if txn.category else None,
            "pending": txn.pending
        })
    
    return {
        "transactions": transactions,
        "has_more": response.has_more,
        "next_cursor": response.next_cursor
    }
