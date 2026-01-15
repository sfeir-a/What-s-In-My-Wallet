# WhatsInMyWallet - API Reference

Complete API documentation for the WhatsInMyWallet platform.

## Base URLs

- **Python API**: `http://localhost:8000`
- **Go WebSocket**: `ws://localhost:8081/ws`
- **Interactive Docs**: `http://localhost:8000/docs`

## Authentication

All authenticated endpoints require a JWT Bearer token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

Get a token by calling `/auth/login` or `/auth/register`.

---

## Authentication Endpoints

### Register User

```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response** (201 Created):
```json
{
  "id": 1,
  "email": "user@example.com",
  "created_at": "2026-01-13T10:00:00"
}
```

### Login

```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Get Current User

```http
GET /auth/me
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "id": 1,
  "email": "user@example.com",
  "created_at": "2026-01-13T10:00:00"
}
```

---

## Plaid Integration Endpoints

### Create Link Token

Initialize Plaid Link for connecting bank accounts.

```http
POST /plaid/create_link_token
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "link_token": "link-sandbox-abc123...",
  "expiration": "2026-01-13T11:00:00Z"
}
```

### Exchange Public Token

Exchange Plaid public token for access token and sync data.

```http
POST /plaid/exchange_public_token
Authorization: Bearer <token>
Content-Type: application/json

{
  "public_token": "public-sandbox-xyz789...",
  "institution_name": "Chase Bank"
}
```

**Response** (200 OK):
```json
{
  "success": true,
  "item_id": "item-xyz789",
  "accounts_synced": 2,
  "transactions_synced": 156
}
```

### Sync All Data

Manually trigger sync for all connected accounts.

```http
POST /plaid/sync
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "success": true,
  "items_synced": 1,
  "transactions_synced": 23
}
```

---

## Transaction Endpoints

### Get Transactions

```http
GET /transactions/?limit=100&skip=0
Authorization: Bearer <token>
```

**Query Parameters**:
- `limit` (optional): Number of transactions to return (default: 100, max: 1000)
- `skip` (optional): Number of transactions to skip (default: 0)

**Response** (200 OK):
```json
[
  {
    "id": 1,
    "amount": 45.67,
    "description": "Starbucks Coffee",
    "category": "Food and Drink",
    "ml_category": "Food & Dining",
    "date": "2026-01-13",
    "is_pending": false
  },
  ...
]
```

### Categorize Transactions

Run ML categorization on all uncategorized transactions.

```http
POST /transactions/categorize
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "success": true,
  "categorized_count": 42
}
```

### Get Spending by Category

```http
GET /transactions/spending_by_category
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "Food & Dining": 456.78,
  "Groceries": 234.56,
  "Transportation": 123.45,
  "Shopping": 789.01,
  ...
}
```

---

## Budget Endpoints

### Get All Budgets

```http
GET /budgets/
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
[
  {
    "id": 1,
    "category": "Food & Dining",
    "monthly_limit": 500.00,
    "alert_threshold": 0.8
  },
  ...
]
```

### Create Budget

```http
POST /budgets/
Authorization: Bearer <token>
Content-Type: application/json

{
  "category": "Food & Dining",
  "monthly_limit": 500.00,
  "alert_threshold": 0.8
}
```

**Response** (201 Created):
```json
{
  "id": 1,
  "category": "Food & Dining",
  "monthly_limit": 500.00,
  "alert_threshold": 0.8
}
```

### Get Budget Status

Get spending status for all budgets in current month.

```http
GET /budgets/status
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "budgets": [
    {
      "budget_id": 1,
      "category": "Food & Dining",
      "limit": 500.00,
      "spent": 423.45,
      "remaining": 76.55,
      "percentage": 84.69,
      "status": "warning"
    },
    ...
  ]
}
```

**Status Values**:
- `ok`: Spending is below alert threshold
- `warning`: Spending exceeded alert threshold but below limit
- `exceeded`: Spending exceeded monthly limit

### Update Budget

```http
PUT /budgets/{budget_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "category": "Food & Dining",
  "monthly_limit": 600.00,
  "alert_threshold": 0.85
}
```

### Delete Budget

```http
DELETE /budgets/{budget_id}
Authorization: Bearer <token>
```

**Response** (204 No Content)

---

## Analytics Endpoints

### Get Spending Forecast

Get predicted spending for next month by category.

```http
GET /analytics/forecast
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "forecast_month": "next_month",
  "predictions": {
    "Food & Dining": 487.23,
    "Groceries": 256.78,
    "Transportation": 145.90,
    ...
  }
}
```

### Get Spending Trends

Get historical spending trends (last 6 months).

```http
GET /analytics/trends
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "monthly_totals": [1234.56, 1456.78, 1345.67, 1567.89, 1678.90, 1789.01],
  "trend": "increasing",
  "average_change": 110.89,
  "category_history": {
    "Food & Dining": [400, 450, 480, 500, 520, 540],
    "Groceries": [200, 220, 210, 230, 240, 250],
    ...
  }
}
```

**Trend Values**:
- `increasing`: Spending is trending up
- `decreasing`: Spending is trending down
- `stable`: Spending is relatively constant
- `insufficient_data`: Not enough data to determine trend

### Get Budget Recommendations

Get AI-recommended budget limits based on spending patterns.

```http
GET /analytics/budget_recommendations
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "recommendations": {
    "Food & Dining": 535.95,
    "Groceries": 282.45,
    "Transportation": 160.49,
    ...
  },
  "note": "Recommendations include a 10% buffer above predicted spending"
}
```

---

## WebSocket Connection

Connect to receive real-time alerts.

```javascript
const userId = 1; // Your user ID
const ws = new WebSocket(`ws://localhost:8081/ws?user_id=${userId}`);

ws.onopen = () => {
  console.log('Connected to alert service');
};

ws.onmessage = (event) => {
  const alert = JSON.parse(event.data);
  console.log('Alert received:', alert);
  // Handle alert: { type, message, timestamp, severity }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected from alert service');
};
```

### Alert Message Format

```json
{
  "type": "budget_exceeded",
  "message": "Budget exceeded for Food & Dining: $523.45 / $500.00",
  "timestamp": "2026-01-13T15:30:00Z",
  "severity": "critical"
}
```

**Alert Types**:
- `unusual_transaction`: Transaction significantly above average
- `large_transaction`: Single transaction over $500
- `budget_warning`: Spending approaching budget limit (>80%)
- `budget_exceeded`: Spending exceeded budget limit

**Severity Levels**:
- `info`: Informational alert
- `warning`: Warning that requires attention
- `critical`: Critical issue requiring immediate attention

---

## Error Responses

All endpoints may return these error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error message"
}
```

---

## Rate Limiting

Currently no rate limiting is implemented in the MVP. In production, consider:
- 100 requests per minute per user for API endpoints
- 1 WebSocket connection per user

---

## Testing

### Using cURL

```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Get transactions (replace TOKEN)
curl -X GET http://localhost:8000/transactions/ \
  -H "Authorization: Bearer TOKEN"
```

### Using Python

```python
import requests

# Login
response = requests.post(
    'http://localhost:8000/auth/login',
    json={'email': 'test@example.com', 'password': 'password123'}
)
token = response.json()['access_token']

# Get transactions
response = requests.get(
    'http://localhost:8000/transactions/',
    headers={'Authorization': f'Bearer {token}'}
)
transactions = response.json()
```

### Using JavaScript (Frontend)

```javascript
// Login
const response = await fetch('http://localhost:8000/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email: 'test@example.com', password: 'password123' })
});
const { access_token } = await response.json();

// Get transactions
const txnResponse = await fetch('http://localhost:8000/transactions/', {
  headers: { 'Authorization': `Bearer ${access_token}` }
});
const transactions = await txnResponse.json();
```

---

## Additional Resources

- **Interactive API Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)
- **OpenAPI Schema**: http://localhost:8000/openapi.json
- **Plaid Documentation**: https://plaid.com/docs/

---

For more information, see the main [README.md](README.md) and [SETUP.md](SETUP.md).
