#!/bin/bash

# Start All Services for WhatsInMyWallet

echo "╔═══════════════════════════════════════════════╗"
echo "║   WhatsInMyWallet - Starting All Services   ║"
echo "╚═══════════════════════════════════════════════╝"
echo ""

# Make scripts executable
chmod +x start-backend.sh start-frontend.sh

# Start backend in background
echo "Starting backend services..."
./start-backend.sh > backend.log 2>&1 &
BACKEND_PID=$!

# Wait for backend to be ready
echo "Waiting for backend to start..."
sleep 5

# Start frontend
echo "Starting frontend..."
./start-frontend.sh

# Cleanup on exit
trap "kill $BACKEND_PID 2>/dev/null" EXIT
