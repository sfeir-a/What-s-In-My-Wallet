#!/bin/bash

# Start Backend Services for WhatsInMyWallet

echo "Starting WhatsInMyWallet Backend Services..."

# Check if virtual environment exists
if [ ! -d "backend/python/venv" ]; then
    echo "Creating Python virtual environment..."
    cd backend/python
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ../..
fi

# Start Python API
echo "Starting Python API on port 8000..."
cd backend/python
source venv/bin/activate
python -m app.main &
PYTHON_PID=$!
cd ../..

echo "Python API started (PID: $PYTHON_PID)"

# Wait a moment for Python to start
sleep 2

# Start Go Alert Service
echo "Starting Go Alert Service on port 8081..."
cd backend/go
go run cmd/alerts/main.go &
GO_PID=$!
cd ../..

echo "Go Alert Service started (PID: $GO_PID)"

echo ""
echo "✓ Backend services are running!"
echo "  - Python API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Go WebSocket: ws://localhost:8081/ws"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for both processes
wait $PYTHON_PID $GO_PID
