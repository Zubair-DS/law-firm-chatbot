#!/usr/bin/env python3
"""
Startup script for Azure App Service
This script initializes the application for production deployment
"""

import os
import sys
import uvicorn
from app.main import app

if __name__ == "__main__":
    # Get port from environment (Azure App Service uses PORT environment variable)
    port = int(os.environ.get("PORT", 8000))
    
    # Run the application
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
