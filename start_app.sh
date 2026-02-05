#!/bin/bash
# Clinical Trials Explorer Startup Script
# Always runs on port 8502

cd "$(dirname "$0")"

echo "Starting Clinical Trials Explorer on port 8502..."
streamlit run streamlit_app/app.py --server.port 8502 --server.address 0.0.0.0 --server.headless true
