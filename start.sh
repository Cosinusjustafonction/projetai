#!/bin/bash

echo "🎓 School Management System - Quick Start"
echo "=========================================="
echo ""

# Check if MongoDB is running
echo "Checking MongoDB connection..."
if mongosh --eval "db.adminCommand('ping')" &> /dev/null; then
    echo "✅ MongoDB is running"
else
    echo "❌ MongoDB is not running. Please start MongoDB first."
    echo "   Run: brew services start mongodb-community@7.0"
    echo "   Or: mongod --dbpath /path/to/data"
    exit 1
fi

echo ""
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "🌱 Seeding database..."
python seed_data.py

echo ""
echo "🚀 Starting backend server..."
echo "   Backend will run at: http://localhost:8000"
echo "   API docs at: http://localhost:8000/docs"
echo ""

# Start backend in background
python -m uvicorn main:app --reload &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

echo ""
echo "📦 Installing frontend dependencies..."
cd frontend
npm install

echo ""
echo "🎨 Starting frontend server..."
echo "   Frontend will run at: http://localhost:3000"
echo ""

# Start frontend
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ Both servers are running!"
echo ""
echo "🌐 Open your browser to:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Wait for user interrupt
wait $BACKEND_PID $FRONTEND_PID
