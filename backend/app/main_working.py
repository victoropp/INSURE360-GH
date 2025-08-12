from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

# Import all endpoint routers
from app.api.v1.endpoints import (
    auth,
    users, 
    products,
    parties,
    quotes,
    policies,
    claims,
    contracts,
    cashflows,
    ifrs17,
    journals,
    solvency,
    reports,
    dashboard,
    subledger,
    customers,
    customer_portal,
    general_ledger,
    configuration,
    exchange_rates
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="INSURE360-GH Platform",
    version="1.0.0",
    description="Complete Insurance Management Platform for Ghana with IFRS17 & NIC Compliance",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3009", "http://localhost:3010", "http://127.0.0.1:3000", "http://127.0.0.1:3009", "http://127.0.0.1:3010", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(products.router, prefix="/api/v1/products", tags=["Products"])
app.include_router(parties.router, prefix="/api/v1/parties", tags=["Parties"])
app.include_router(quotes.router, prefix="/api/v1/quotes", tags=["Quotes"])
app.include_router(policies.router, prefix="/api/v1/policies", tags=["Policies"])
app.include_router(claims.router, prefix="/api/v1/claims", tags=["Claims"])
app.include_router(contracts.router, prefix="/api/v1/contracts", tags=["Contract Groups"])
app.include_router(cashflows.router, prefix="/api/v1/cashflows", tags=["Cash Flows"])
app.include_router(ifrs17.router, prefix="/api/v1/ifrs17", tags=["IFRS17"])
app.include_router(journals.router, prefix="/api/v1/journals", tags=["General Ledger"])
app.include_router(solvency.router, prefix="/api/v1/solvency", tags=["Solvency"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(subledger.router, prefix="/api/v1/subledger", tags=["Subledger"])
app.include_router(customers.router, prefix="/api/v1/customers", tags=["Customers"])
app.include_router(customer_portal.router, prefix="/api/v1/customer", tags=["Customer Portal"])
app.include_router(general_ledger.router, prefix="/api/v1/general-ledger", tags=["General Ledger"])
app.include_router(configuration.router, prefix="/api/v1/configuration", tags=["Configuration"])
app.include_router(exchange_rates.router, prefix="/api/v1/exchange-rates", tags=["Exchange Rates"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to INSURE360-GH Platform",
        "version": "1.0.0",
        "description": "Complete Insurance Management Platform for Ghana",
        "features": [
            "IFRS17 Measurement & Reporting",
            "NIC Ghana Solvency Calculation", 
            "Core Insurance Operations",
            "General Ledger & Subledger",
            "Mobile Money Integration",
            "Real-time Analytics"
        ],
        "docs": "/api/v1/docs",
        "redoc": "/api/v1/redoc"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "platform": "INSURE360-GH",
        "version": "1.0.0",
        "environment": "development",
        "components": {
            "api_gateway": "operational",
            "ifrs17_engine": "operational", 
            "solvency_calculator": "operational",
            "general_ledger": "operational",
            "mobile_money": "operational"
        }
    }

@app.get("/api/v1/dashboard")
async def get_dashboard():
    return {
        "summary": {
            "total_policies": 1247,
            "active_policies": 1189,
            "total_claims": 89,
            "pending_claims": 23,
            "total_premium_ytd": 12450000.00,
            "claims_paid_ytd": 3890000.00
        },
        "kpis": {
            "loss_ratio": 31.2,
            "expense_ratio": 24.8,
            "combined_ratio": 56.0,
            "solvency_ratio": 185.6,
            "roa": 12.3,
            "roe": 18.7
        },
        "ifrs17": {
            "csm_balance": 2560000.00,
            "insurance_revenue_ytd": 8230000.00,
            "insurance_service_expenses_ytd": 6890000.00,
            "net_insurance_result": 1340000.00,
            "risk_adjustment": 450000.00
        },
        "operational": {
            "quotes_generated_month": 234,
            "policies_bound_month": 156,
            "claims_reported_month": 23,
            "claims_settled_month": 19,
            "nps_score": 72
        }
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting INSURE360-GH Platform...")
    uvicorn.run(app, host="0.0.0.0", port=8000)