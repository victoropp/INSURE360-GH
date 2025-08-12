from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from decimal import Decimal
import logging
import uuid

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic Models
class PolicyCreate(BaseModel):
    policy_number: str
    product_type: str
    customer_name: str
    premium: float
    sum_insured: float
    start_date: date
    end_date: date

class ClaimCreate(BaseModel):
    claim_number: str
    policy_id: str
    claim_amount: float
    claim_date: date
    description: str

class IFRS17CalculationRequest(BaseModel):
    contract_group_id: str
    reporting_date: date
    calculation_type: str  # "GMM", "PAA", "VFA"

class SolvencyCalculationRequest(BaseModel):
    reporting_date: date
    entity_id: str

# Response Models
class PolicyResponse(BaseModel):
    id: str
    policy_number: str
    product_type: str
    customer_name: str
    premium: float
    sum_insured: float
    start_date: date
    end_date: date
    status: str
    created_at: datetime

class ClaimResponse(BaseModel):
    id: str
    claim_number: str
    policy_id: str
    claim_amount: float
    claim_date: date
    description: str
    status: str
    created_at: datetime

class IFRS17Result(BaseModel):
    contract_group_id: str
    reporting_date: date
    csm_opening: float
    csm_interest: float
    csm_release: float
    csm_closing: float
    risk_adjustment: float
    best_estimate_liabilities: float
    insurance_revenue: float
    insurance_service_expense: float

class SolvencyResult(BaseModel):
    entity_id: str
    reporting_date: date
    solvency_ratio: float
    capital_available: float
    capital_required: float
    minimum_capital_requirement: float
    status: str

# In-memory storage (for demo)
policies_db = {}
claims_db = {}
ifrs17_results = {}
solvency_results = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("[START] INSURE360-GH Full Platform Starting...")
    # Initialize demo data
    demo_policy_id = str(uuid.uuid4())
    policies_db[demo_policy_id] = {
        "id": demo_policy_id,
        "policy_number": "POL-2024-001",
        "product_type": "Motor Insurance",
        "customer_name": "John Doe",
        "premium": 1500.00,
        "sum_insured": 50000.00,
        "start_date": date(2024, 1, 1),
        "end_date": date(2024, 12, 31),
        "status": "active",
        "created_at": datetime.now()
    }
    yield
    logger.info("[SHUTDOWN] INSURE360-GH Full Platform Shutting down...")

app = FastAPI(
    title="INSURE360-GH Full Platform API",
    description="Complete Insurance Management Platform with IFRS17 and NIC Compliance",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002", "http://localhost:3003"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Welcome to INSURE360-GH Full Platform",
        "version": "2.0.0",
        "features": [
            "Policy Management",
            "Claims Processing",
            "IFRS17 Calculations",
            "NIC Solvency Monitoring",
            "Customer Management",
            "Product Configuration"
        ],
        "status": "operational"
    }

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "INSURE360-GH Full Platform",
        "timestamp": datetime.now().isoformat()
    }

# Dashboard metrics
@app.get("/api/v1/dashboard/metrics")
async def get_dashboard_metrics():
    return {
        "activePolicies": len([p for p in policies_db.values() if p["status"] == "active"]),
        "totalPremium": sum(p["premium"] for p in policies_db.values()),
        "pendingClaims": len([c for c in claims_db.values() if c["status"] == "pending"]),
        "claimsRatio": 65.5,
        "solvencyRatio": 185,
        "csmBalance": 1500000,
        "riskAdjustment": 450000,
        "onerousContracts": 3,
        "newCustomersThisMonth": 23,
        "policiesIssuedToday": 5
    }

# Policy Management
@app.get("/api/v1/policies", response_model=List[PolicyResponse])
async def get_policies(skip: int = 0, limit: int = 100):
    policies = list(policies_db.values())[skip:skip + limit]
    return policies

@app.post("/api/v1/policies", response_model=PolicyResponse)
async def create_policy(policy: PolicyCreate):
    policy_id = str(uuid.uuid4())
    new_policy = {
        "id": policy_id,
        **policy.dict(),
        "status": "active",
        "created_at": datetime.now()
    }
    policies_db[policy_id] = new_policy
    return new_policy

@app.get("/api/v1/policies/{policy_id}", response_model=PolicyResponse)
async def get_policy(policy_id: str):
    if policy_id not in policies_db:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policies_db[policy_id]

# Claims Management
@app.get("/api/v1/claims", response_model=List[ClaimResponse])
async def get_claims(skip: int = 0, limit: int = 100):
    claims = list(claims_db.values())[skip:skip + limit]
    return claims

@app.post("/api/v1/claims", response_model=ClaimResponse)
async def create_claim(claim: ClaimCreate):
    claim_id = str(uuid.uuid4())
    new_claim = {
        "id": claim_id,
        **claim.dict(),
        "status": "pending",
        "created_at": datetime.now()
    }
    claims_db[claim_id] = new_claim
    return new_claim

@app.get("/api/v1/claims/{claim_id}", response_model=ClaimResponse)
async def get_claim(claim_id: str):
    if claim_id not in claims_db:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claims_db[claim_id]

@app.put("/api/v1/claims/{claim_id}/approve")
async def approve_claim(claim_id: str):
    if claim_id not in claims_db:
        raise HTTPException(status_code=404, detail="Claim not found")
    claims_db[claim_id]["status"] = "approved"
    return {"message": "Claim approved", "claim_id": claim_id}

# IFRS17 Calculations
@app.post("/api/v1/ifrs17/calculate", response_model=IFRS17Result)
async def calculate_ifrs17(request: IFRS17CalculationRequest):
    # Simulate IFRS17 calculation
    result = IFRS17Result(
        contract_group_id=request.contract_group_id,
        reporting_date=request.reporting_date,
        csm_opening=1000000,
        csm_interest=25000,
        csm_release=50000,
        csm_closing=975000,
        risk_adjustment=150000,
        best_estimate_liabilities=2500000,
        insurance_revenue=500000,
        insurance_service_expense=350000
    )
    
    result_id = f"{request.contract_group_id}_{request.reporting_date}"
    ifrs17_results[result_id] = result
    return result

@app.get("/api/v1/ifrs17/results")
async def get_ifrs17_results():
    return list(ifrs17_results.values())

@app.get("/api/v1/ifrs17/csm-rollforward")
async def get_csm_rollforward():
    return {
        "opening_balance": 1000000,
        "new_business": 150000,
        "interest_accretion": 25000,
        "changes_in_estimates": -20000,
        "csm_release": -50000,
        "closing_balance": 1105000,
        "period": "2024-Q1"
    }

# Solvency Calculations
@app.post("/api/v1/solvency/calculate", response_model=SolvencyResult)
async def calculate_solvency(request: SolvencyCalculationRequest):
    # Simulate NIC solvency calculation
    result = SolvencyResult(
        entity_id=request.entity_id,
        reporting_date=request.reporting_date,
        solvency_ratio=185.5,
        capital_available=5000000,
        capital_required=2700000,
        minimum_capital_requirement=2000000,
        status="healthy"
    )
    
    result_id = f"{request.entity_id}_{request.reporting_date}"
    solvency_results[result_id] = result
    return result

@app.get("/api/v1/solvency/status")
async def get_solvency_status():
    return {
        "current_ratio": 185.5,
        "minimum_ratio": 150,
        "status": "healthy",
        "capital_buffer": 1300000,
        "risk_categories": {
            "market_risk": 500000,
            "credit_risk": 800000,
            "operational_risk": 400000,
            "insurance_risk": 1000000
        }
    }

# Customer Management
@app.get("/api/v1/customers")
async def get_customers():
    return [
        {"id": "1", "name": "John Doe", "email": "john@example.com", "policies": 2, "total_premium": 3000},
        {"id": "2", "name": "Jane Smith", "email": "jane@example.com", "policies": 1, "total_premium": 1500},
        {"id": "3", "name": "Bob Johnson", "email": "bob@example.com", "policies": 3, "total_premium": 4500}
    ]

# Product Management
@app.get("/api/v1/products")
async def get_products():
    return [
        {
            "id": "1",
            "name": "Motor Comprehensive",
            "category": "Motor",
            "min_premium": 1000,
            "max_sum_insured": 100000,
            "features": ["Third Party Liability", "Own Damage", "Personal Accident"]
        },
        {
            "id": "2",
            "name": "Home Insurance",
            "category": "Property",
            "min_premium": 500,
            "max_sum_insured": 500000,
            "features": ["Building Cover", "Contents Cover", "Natural Disasters"]
        },
        {
            "id": "3",
            "name": "Life Term Insurance",
            "category": "Life",
            "min_premium": 200,
            "max_sum_insured": 1000000,
            "features": ["Death Benefit", "Critical Illness", "Disability Cover"]
        }
    ]

# Reports
@app.get("/api/v1/reports/summary")
async def get_reports_summary():
    return {
        "monthly_summary": {
            "gross_written_premium": 2567890,
            "claims_paid": 1678900,
            "operating_expenses": 456789,
            "net_profit": 432201
        },
        "year_to_date": {
            "gross_written_premium": 15678900,
            "claims_paid": 10234567,
            "operating_expenses": 2345678,
            "net_profit": 3098655
        },
        "key_ratios": {
            "loss_ratio": 65.4,
            "expense_ratio": 17.8,
            "combined_ratio": 83.2,
            "return_on_equity": 12.5
        }
    }

# Compliance Dashboard
@app.get("/api/v1/compliance/status")
async def get_compliance_status():
    return {
        "nic_requirements": {
            "solvency_ratio": {"required": 150, "actual": 185.5, "status": "compliant"},
            "minimum_capital": {"required": 2000000, "actual": 5000000, "status": "compliant"},
            "technical_provisions": {"status": "compliant", "last_review": "2024-01-15"}
        },
        "ifrs17_compliance": {
            "implementation_status": "fully_compliant",
            "last_audit": "2024-01-01",
            "next_audit": "2024-04-01"
        },
        "pending_actions": [
            "Quarterly solvency submission due in 15 days",
            "Annual IFRS17 disclosure preparation"
        ]
    }

# Analytics
@app.get("/api/v1/analytics/trends")
async def get_analytics_trends():
    return {
        "premium_trend": [
            {"month": "Jan", "value": 2100000},
            {"month": "Feb", "value": 2350000},
            {"month": "Mar", "value": 2567890}
        ],
        "claims_trend": [
            {"month": "Jan", "value": 1400000},
            {"month": "Feb", "value": 1550000},
            {"month": "Mar", "value": 1678900}
        ],
        "customer_acquisition": [
            {"month": "Jan", "new_customers": 45},
            {"month": "Feb", "new_customers": 52},
            {"month": "Mar", "new_customers": 61}
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)