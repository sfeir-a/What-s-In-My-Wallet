# 🚀 Quick Start Guide - WhatsInMyWallet

Get up and running in 5 minutes!

## Step 1: Get Plaid Credentials (2 minutes)

1. Go to https://dashboard.plaid.com/signup
2. Sign up for a free account
3. Navigate to **Team Settings** → **Keys**
4. Copy your **Sandbox** credentials:
   - Client ID
   - Sandbox secret

## Step 2: Configure Environment (30 seconds)

```bash
cd WhatsInMyWallet
cp .env.template .env
```

Edit `.env` and add your Plaid credentials:
```bash
PLAID_CLIENT_ID=your_client_id_here
PLAID_SECRET=your_sandbox_secret_here
```

## Step 3: Start the Application (1 minute)

```bash
chmod +x start-all.sh
./start-all.sh
```

This will:
- Install all dependencies
- Start Python API (port 8000)
- Start Go Alert Service (port 8081)
- Start React Frontend (port 3000)

## Step 4: Open the App (30 seconds)

1. Open http://localhost:3000 in your browser
2. Click **"Don't have an account? Register"**
3. Enter any email and password
4. Click **"Create Account"**

## Step 5: Connect a Bank Account (1 minute)

1. Click **"Connect Bank Account"**
2. In Plaid Link, select **"Chase Bank"**
3. Use test credentials:
   - Username: `user_good`
   - Password: `pass_good`
4. Select accounts and click **Continue**

## 🎉 You're Done!

Your dashboard will now show:
- 📊 Spending by category chart
- 📈 Monthly spending trends
- 💰 Budget tracking
- 📝 Transaction history
- 🔮 Next month forecast

## Test Features

### View Real-time Alerts
- Alerts appear in the top-right corner
- The Go service monitors transactions every 30 seconds

### Explore the API
- Visit http://localhost:8000/docs
- Try endpoints directly in the browser

### Check Budget Status
- Create budgets from the API docs
- See budget cards appear on dashboard

## Troubleshooting

**Ports already in use?**
```bash
# Mac/Linux
lsof -ti:8000 | xargs kill
lsof -ti:8081 | xargs kill
lsof -ti:3000 | xargs kill
```

**Dependencies not installing?**
```bash
# Python
cd backend/python
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Node
cd frontend
npm install

# Go
cd backend/go
go mod download
```

**Need help?**
- Check [SETUP.md](SETUP.md) for detailed instructions
- See [API_REFERENCE.md](API_REFERENCE.md) for API details
- Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for architecture overview

## What's Next?

- 🔗 Connect multiple bank accounts
- 📊 Set up budgets for different categories
- 📧 Configure email alerts (optional)
- 📱 Explore the interactive dashboard
- 🎯 Track your spending patterns

Happy budgeting! 💰
