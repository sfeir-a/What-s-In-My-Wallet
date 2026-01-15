# WhatsInMyWallet - Personal Finance Analytics Dashboard

A comprehensive financial dashboard that aggregates data from multiple bank accounts, provides ML-powered expense categorization, predictive budgeting, and real-time alerts.

![Tech Stack](https://img.shields.io/badge/Frontend-React%2018-61dafb)
![Tech Stack](https://img.shields.io/badge/API-Python%20FastAPI-009688)
![Tech Stack](https://img.shields.io/badge/Realtime-Go%20WebSocket-00add8)
![Tech Stack](https://img.shields.io/badge/ML-scikit--learn-f7931e)
![Tech Stack](https://img.shields.io/badge/Bank%20API-Plaid-000000)

## Features

✅ **Bank Account Integration** - Connect multiple accounts via Plaid Sandbox  
✅ **ML Expense Categorization** - Automatic transaction categorization using scikit-learn  
✅ **Predictive Budgeting** - Forecast future spending with time-series analysis  
✅ **Interactive Visualizations** - Beautiful charts powered by Recharts  
✅ **Real-time Alerts** - WebSocket + Email notifications for unusual activity  
✅ **Budget Tracking** - Set limits and get alerts when approaching thresholds  

## Architecture

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│  React Frontend │◄────►│  Python FastAPI  │◄────►│  Plaid API      │
│  (Port 3000)    │      │  (Port 8000)     │      │  (Sandbox)      │
└─────────────────┘      └──────────────────┘      └─────────────────┘
        │                         │
        │                         ▼
        │                  ┌──────────────┐
        │                  │  SQLite DB   │
        │                  └──────────────┘
        │                         │
        ▼                         ▼
┌─────────────────┐      ┌──────────────────┐
│  Go WebSocket   │◄────►│  Alert Engine    │
│  (Port 8081)    │      │  + Email Service │
└─────────────────┘      └──────────────────┘
```

## Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Frontend | React 18 + TypeScript + TailwindCSS | Modern, responsive UI |
| Charts | Recharts | Data visualization |
| API | Python FastAPI | REST API endpoints |
| ML | scikit-learn | Transaction categorization |
| Real-time | Go + Gorilla WebSocket | Live alerts |
| Email | Go SMTP | Email notifications |
| Database | SQLite + SQLAlchemy | Data persistence |
| Bank API | Plaid Sandbox | Bank connectivity |

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.10+
- Go 1.21+

### Installation

1. **Clone and Setup**
   ```bash
   git clone <repo-url>
   cd WhatsInMyWallet
   cp .env.template .env
   ```

2. **Get Plaid Credentials** (Free)
   - Sign up at [Plaid Dashboard](https://dashboard.plaid.com/signup)
   - Get your Sandbox API keys
   - Add to `.env` file

3. **Start All Services**
   ```bash
   chmod +x start-all.sh
   ./start-all.sh
   ```

4. **Access the App**
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs

📖 **Detailed setup instructions**: See [SETUP.md](SETUP.md)

## Project Structure

```
WhatsInMyWallet/
├── frontend/                    # React + TypeScript
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   ├── pages/               # Login & Dashboard
│   │   ├── hooks/               # Custom React hooks
│   │   ├── services/            # API client
│   │   └── types/               # TypeScript definitions
│   └── package.json
├── backend/
│   ├── python/                  # FastAPI service
│   │   ├── app/
│   │   │   ├── api/             # REST endpoints
│   │   │   ├── models/          # SQLAlchemy models
│   │   │   ├── services/        # Business logic
│   │   │   ├── ml/              # ML categorization
│   │   │   └── plaid/           # Plaid integration
│   │   └── requirements.txt
│   └── go/                      # Go real-time service
│       ├── cmd/alerts/          # Main entry point
│       └── internal/
│           ├── websocket/       # WebSocket server
│           ├── monitor/         # Transaction monitoring
│           └── email/           # Email notifications
├── data/                        # SQLite database
└── start-all.sh                 # Startup script
```

## Key Features Explained

### 1. ML-Powered Categorization
- Uses TF-IDF vectorization + Naive Bayes classifier
- Trained on common transaction patterns
- Automatically categorizes new transactions
- Categories: Food, Shopping, Transportation, Bills, etc.

### 2. Predictive Budgeting
- Analyzes 6 months of spending history
- Uses linear regression for forecasting
- Predicts next month spending by category
- Provides budget recommendations with 10% buffer

### 3. Real-time Alert System
- Monitors transactions every 30 seconds
- Detects unusual spending patterns (>3x average)
- Flags large transactions (>$500)
- Tracks budget thresholds (80%, 100%)
- Sends alerts via WebSocket AND email

### 4. Interactive Dashboard
- Spending breakdown pie chart
- Monthly trend line chart
- Budget status cards with progress bars
- Transaction history table
- Next month forecast display

## API Endpoints

### Authentication
- `POST /auth/register` - Create account
- `POST /auth/login` - Get JWT token
- `GET /auth/me` - Get current user

### Plaid Integration
- `POST /plaid/create_link_token` - Initialize Plaid Link
- `POST /plaid/exchange_public_token` - Connect bank account
- `POST /plaid/sync` - Sync all transactions

### Transactions
- `GET /transactions/` - Get user transactions
- `POST /transactions/categorize` - Run ML categorization
- `GET /transactions/spending_by_category` - Get spending breakdown

### Budgets
- `GET /budgets/` - Get all budgets
- `POST /budgets/` - Create budget
- `GET /budgets/status` - Get budget status with spending

### Analytics
- `GET /analytics/forecast` - Get spending forecast
- `GET /analytics/trends` - Get historical trends
- `GET /analytics/budget_recommendations` - Get AI recommendations

## Development

### Running Individual Services

**Python API:**
```bash
cd backend/python
source venv/bin/activate
python -m app.main
```

**Go Alert Service:**
```bash
cd backend/go
go run cmd/alerts/main.go
```

**React Frontend:**
```bash
cd frontend
npm start
```

### Testing with Plaid Sandbox

Use these test credentials in Plaid Link:
- Username: `user_good`
- Password: `pass_good`
- MFA: `1234` (if prompted)

### Database Management

```bash
# View database
sqlite3 data/finance.db

# Reset database
rm data/finance.db
# Restart Python API to recreate
```

## Configuration

Key environment variables in `.env`:

```bash
# Python API
JWT_SECRET_KEY=your-secret-key

# Plaid (Required)
PLAID_CLIENT_ID=your-client-id
PLAID_SECRET=your-sandbox-secret
PLAID_ENV=sandbox

# Email (Optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## Screenshots

### Dashboard View
- Real-time spending analytics
- Category breakdown charts
- Budget tracking cards
- Transaction history

### Real-time Alerts
- WebSocket-based live notifications
- Email alerts with HTML templates
- Severity levels (info, warning, critical)

### Plaid Bank Connection
- Secure OAuth flow
- Automatic transaction sync
- Multi-account support

## Troubleshooting

Common issues and solutions in [SETUP.md](SETUP.md#troubleshooting)

## Future Enhancements

- [ ] Multi-user support with shared budgets
- [ ] Mobile app (React Native)
- [ ] Investment tracking
- [ ] Bill payment reminders
- [ ] Savings goals with progress tracking
- [ ] Export reports (PDF, CSV)
- [ ] Dark mode
- [ ] Docker deployment

## Contributing

This is an MVP project built for educational purposes. Feel free to fork and extend!

## License

MIT

## Acknowledgments

- **Plaid** for bank connectivity API
- **FastAPI** for the excellent Python web framework
- **Go** for high-performance real-time services
- **React** and **TailwindCSS** for the frontend
- **Recharts** for beautiful data visualization

---

**WhatsInMyWallet** - Take control of your finances with ML-powered insights! 💰
