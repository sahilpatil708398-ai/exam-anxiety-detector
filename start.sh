#!/bin/bash
echo "============================================"
echo "  Exam Anxiety Detector - Starting Up"
echo "============================================"
echo ""

cd "$(dirname "$0")/backend"

echo "[1/3] Installing Python dependencies..."
pip install -r requirements.txt -q

echo "[2/3] Starting Flask backend server..."
python app.py &
FLASK_PID=$!

sleep 2

echo "[3/3] Opening frontend in browser..."
if command -v xdg-open &> /dev/null; then
    xdg-open ../frontend/index.html
elif command -v open &> /dev/null; then
    open ../frontend/index.html
else
    echo "Please open frontend/index.html in your browser manually."
fi

echo ""
echo "============================================"
echo "  Backend: http://localhost:5000"
echo "  Press Ctrl+C to stop"
echo "============================================"
wait $FLASK_PID
