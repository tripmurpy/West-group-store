#!/bin/bash
# ---------------------------------------------------------
# Benny Deployment Script
# ---------------------------------------------------------

echo "--- Starting Benny Backend Deployment ---"
echo "Working directory: $(pwd)"

# 1. Install dependencies from root requirements.txt
# (Nixpacks usually does this, but we force it to be sure)
echo "Ensuring dependencies are installed..."
pip install --no-cache-dir -r requirements.txt

# 2. Verify backend directory exists
if [ ! -d "backend" ]; then
    echo "ERROR: 'backend' directory not found in $(pwd)!"
    ls -la
    exit 1
fi

# 3. Enter backend directory
cd backend
echo "Moved to: $(pwd)"

# 4. Start the server
# We use 'python -m uvicorn' to ensure the installed package is used correctly
# We use 'main:app' because we are inside the 'backend' folder
echo "Launching Uvicorn server on port ${PORT:-8000}..."
exec python -m uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --log-level debug
