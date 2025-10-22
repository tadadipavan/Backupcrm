#!/usr/bin/env bash
set -e

# Create and activate venv
if [ ! -d "backend/.venv" ]; then
  python3 -m venv backend/.venv
fi
source backend/.venv/bin/activate

# Install backend deps
pip install -U pip
pip install -r backend/requirements.txt

# Alembic migrations
pushd backend > /dev/null
alembic upgrade head || alembic revision --autogenerate -m "init" && alembic upgrade head
popd > /dev/null

# Frontend deps
if [ ! -d "frontend/node_modules" ]; then
  npm --prefix frontend install
fi

# Run backend
uvicorn backend.main:app --reload --port 8000 &
BACK_PID=$!

# Run frontend
npm --prefix frontend run dev &
FRONT_PID=$!

echo "CRM running at http://localhost:5001"
echo "Backend running at http://localhost:8000"

echo "Press Ctrl+C to stop"
wait $BACK_PID $FRONT_PID
