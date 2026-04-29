#!/usr/bin/env python3
"""
AgroCarbon Backend Startup Script
Run from the /backend directory:
    python start.py
"""
import os
import sys
import subprocess

# Ensure we run from backend dir so imports work
backend_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(backend_dir)
sys.path.insert(0, backend_dir)

if __name__ == "__main__":
    print("=" * 55)
    print("  🌱 AgroCarbon Backend")
    print("  API:  http://127.0.0.1:8000")
    print("  Docs: http://127.0.0.1:8000/docs")
    print("=" * 55)

    try:
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except ImportError:
        print("\n❌ Dependencies missing. Install them first:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
