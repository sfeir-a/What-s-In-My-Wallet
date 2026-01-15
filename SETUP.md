# WhatsInMyWallet - Setup Guide

## Prerequisites

Make sure you have the following installed:

- **Node.js** 18+ ([Download](https://nodejs.org/))
- **Python** 3.10+ ([Download](https://www.python.org/downloads/))
- **Go** 1.21+ ([Download](https://go.dev/dl/))
- **Git** ([Download](https://git-scm.com/downloads))

## Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd WhatsInMyWallet
```

### 2. Environment Configuration

Copy the environment template and configure it:

```bash
cp .env.template .env
```

Edit `.env` with your configuration:

```bash
# Required: Plaid Sandbox Credentials
PLAID_CLIENT_ID=your-plaid-client-id
PLAID_SECRET=your-plaid-sandbox-secret

# Optional: Email Notifications
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### 3. Get Plaid Credentials

1. Sign up for a free account at [Plaid Dashboard](https://dashboard.plaid.com/signup)
2. Go to Team Settings > Keys
3. Copy your **Sandbox** credentials
4. Paste them into your `.env` file

### 4. Start All Services

#### Option A: Use the Startup Script (Recommended)

```bash
chmod +x start-all.sh
./start-all.sh
```

#### Option B: Start Services Manually

**Terminal 1 - Python API:**
```bash
cd backend/python
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m app.main
```

**Terminal 2 - Go Alert Service:**
```bash
cd backend/go
go mod download
go run cmd/alerts/main.go
```

**Terminal 3 - React Frontend:**
```bash
cd frontend
npm install
npm start
```

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **API Base URL**: http://localhost:8000
- **WebSocket**: ws://localhost:8081/ws

## First Time Usage

1. **Register an Account**
   - Open http://localhost:3000
   - Click "Don't have an account? Register"
   - Enter your email and password

2. **Connect a Bank Account**
   - Click "Connect Bank Account"
   - Plaid Link will open
   - Select "Chase Bank" (or any bank in sandbox)
   - Use test credentials: `user_good` / `pass_good`
   - Select accounts to connect

3. **Explore Your Dashboard**
   - View spending by category
   - See spending trends
   - Check budget status
   - Review recent transactions
   - Get spending forecasts

## Email Notifications (Optional)

To enable email alerts:

### Gmail Setup

1. Enable 2-Factor Authentication on your Google account
2. Generate an App Password:
   - Go to https://myaccount.google.com/apppasswords
   - Create a new app password
   - Copy the password
3. Update `.env`:
   ```
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-16-char-app-password
   ```

### Mailtrap (For Testing)

1. Sign up at [Mailtrap.io](https://mailtrap.io/)
2. Get SMTP credentials
3. Update `.env`:
   ```
   SMTP_HOST=sandbox.smtp.mailtrap.io
   SMTP_PORT=2525
   SMTP_USERNAME=your-mailtrap-username
   SMTP_PASSWORD=your-mailtrap-password
   ```

## Troubleshooting

### Port Already in Use

If you get "address already in use" errors:

```bash
# Kill processes on specific ports (Mac/Linux)
lsof -ti:8000 | xargs kill  # Python API
lsof -ti:8081 | xargs kill  # Go service
lsof -ti:3000 | xargs kill  # React frontend
```

### Python Module Not Found

```bash
cd backend/python
source venv/bin/activate
pip install -r requirements.txt
```

### Database Errors

Delete and recreate the database:

```bash
rm -rf data/finance.db
# Restart the Python API - it will recreate the database
```

### Plaid Link Not Opening

- Make sure your `PLAID_CLIENT_ID` and `PLAID_SECRET` are correct
- Verify you're using **Sandbox** credentials (not Development or Production)
- Check browser console for errors

## Development Tips

### API Documentation

FastAPI provides interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Database Location

The SQLite database is stored at: `data/finance.db`

### Testing WebSocket Alerts

You can test WebSocket connection using:

```javascript
// In browser console at localhost:3000
const ws = new WebSocket('ws://localhost:8081/ws?user_id=1');
ws.onmessage = (event) => console.log('Alert:', event.data);
```

### Viewing Logs

```bash
# Backend logs (if using start-all.sh)
tail -f backend.log

# Manual terminal logs
# Just check the terminal where each service is running
```

## Next Steps

- Add more bank accounts
- Set up budgets for categories
- Explore spending forecasts
- Monitor real-time alerts
- Review ML-categorized transactions

## Support

For issues, check:
1. All services are running
2. Environment variables are set
3. Plaid credentials are valid
4. Database file exists and is writable
5. No port conflicts

Enjoy managing your finances with WhatsInMyWallet! 💰
