#!/bin/bash

# Start Frontend for WhatsInMyWallet

echo "Starting WhatsInMyWallet Frontend..."

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

echo "Starting React development server on port 3000..."
npm start
