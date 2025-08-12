#!/bin/bash

echo "===================================================="
echo "     INSURE360-GH SYSTEM STARTUP"
echo "===================================================="
echo ""

# Check if Docker is running
if ! docker version > /dev/null 2>&1; then
    echo "ERROR: Docker is not running. Please start Docker first."
    exit 1
fi

echo "[1/5] Starting infrastructure services..."
docker-compose up -d postgres redis zookeeper kafka

echo ""
echo "[2/5] Waiting for database to be ready..."
sleep 10

echo ""
echo "[3/5] Initializing database with demo data..."
cd backend
python scripts/initialize_demo_data.py
cd ..

echo ""
echo "[4/5] Starting backend services..."
docker-compose up -d backend celery-worker celery-beat

echo ""
echo "[5/5] Starting frontend application..."
docker-compose up -d frontend nginx prometheus grafana

echo ""
echo "===================================================="
echo "     SYSTEM STARTUP COMPLETE!"
echo "===================================================="
echo ""
echo "Access Points:"
echo "  - Frontend:    http://localhost:3000"
echo "  - API Docs:    http://localhost:8000/api/v1/docs"
echo "  - Grafana:     http://localhost:3001 (admin/admin)"
echo "  - Prometheus:  http://localhost:9090"
echo ""
echo "Login Credentials:"
echo "  - Admin:       username=admin, password=admin123"
echo "  - Underwriter: username=underwriter, password=admin123"
echo "  - Claims:      username=claims_officer, password=admin123"
echo "  - Actuary:     username=actuary, password=admin123"
echo ""
echo "To stop the system, run: docker-compose down"
echo ""