#!/bin/bash
# Move to backend directory to run the server with correct context
cd backend
# Start the FastAPI server using uvicorn
# Using 0.0.0.0 and $PORT is required for Railway/Cloud deployments
uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
