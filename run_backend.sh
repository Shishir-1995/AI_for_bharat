#!/bin/bash

# Clinical Documentation Assistant - Backend Startup Script

# Set PYTHONPATH to include the project root
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Run the FastAPI application with uvicorn
python3 -m uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload

