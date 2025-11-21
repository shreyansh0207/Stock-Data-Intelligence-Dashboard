#!/usr/bin/env python3
"""Simple script to run the Stock Data Intelligence Dashboard."""
import uvicorn
import config

if __name__ == "__main__":
    print("🚀 Starting Stock Data Intelligence Dashboard...")
    print(f"📊 API will be available at http://localhost:{config.API_PORT}")
    print(f"📝 API Docs will be available at http://localhost:{config.API_PORT}/docs")
    print(f"🎨 Dashboard will be available at http://localhost:{config.API_PORT}/")
    print("\nInitializing stock data on first run...")
    uvicorn.run("main:app", host=config.API_HOST, port=config.API_PORT, reload=True)

