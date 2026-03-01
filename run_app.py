#!/usr/bin/env python3
"""
Clinical Documentation Assistant - Application Runner
Run this script from the project root directory
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

if __name__ == "__main__":
    import uvicorn
    
    print("=" * 70)
    print("Clinical Documentation Assistant - Backend Server")
    print("=" * 70)
    print(f"Project Root: {project_root}")
    print(f"Python Path: {sys.path[0]}")
    print("=" * 70)
    print("\nStarting server...")
    print("API will be available at: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("Press CTRL+C to stop the server")
    print("=" * 70)
    print()
    
    # Run the FastAPI application
    uvicorn.run(
        "app.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
