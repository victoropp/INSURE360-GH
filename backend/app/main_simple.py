from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("[START] INSURE360-GH API Server Starting...")
    yield
    logger.info("[SHUTDOWN] INSURE360-GH API Server Shutting down...")

app = FastAPI(
    title="INSURE360-GH API",
    description="Insurance Management Platform for Ghana",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Welcome to INSURE360-GH API",
        "version": "1.0.0",
        "status": "operational"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "INSURE360-GH API"
    }

@app.get("/api/v1/test")
async def test_endpoint():
    return {
        "message": "API is working",
        "endpoints": [
            "/api/v1/policies",
            "/api/v1/claims", 
            "/api/v1/customers",
            "/api/v1/ifrs17/calculations"
        ]
    }

# Demo endpoints
@app.get("/api/v1/policies")
async def get_policies():
    return {
        "policies": [
            {"id": 1, "policy_number": "POL-2024-001", "customer": "John Doe", "premium": 1500.00, "status": "active"},
            {"id": 2, "policy_number": "POL-2024-002", "customer": "Jane Smith", "premium": 2000.00, "status": "active"}
        ],
        "total": 2
    }

@app.get("/api/v1/claims")
async def get_claims():
    return {
        "claims": [
            {"id": 1, "claim_number": "CLM-2024-001", "policy": "POL-2024-001", "amount": 5000.00, "status": "processing"},
            {"id": 2, "claim_number": "CLM-2024-002", "policy": "POL-2024-002", "amount": 3000.00, "status": "approved"}
        ],
        "total": 2
    }

@app.get("/api/v1/customers")
async def get_customers():
    return {
        "customers": [
            {"id": 1, "name": "John Doe", "email": "john@example.com", "policies": 1},
            {"id": 2, "name": "Jane Smith", "email": "jane@example.com", "policies": 1}
        ],
        "total": 2
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)