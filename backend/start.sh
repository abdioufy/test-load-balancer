#!/bin/bash

echo "================================="
echo "Starting WebSocket server on port 8765..."
python3 websocket_server.py &
WS_PID=$!
echo "WebSocket server started (PID: $WS_PID)"
echo "================================="
sleep 2
echo "Starting Streamlit on port 8501..."
streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true
