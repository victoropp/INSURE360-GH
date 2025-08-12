from fastapi import APIRouter

from app.api.v1.endpoints import (
    quotes,
    policies,
    claims,
    ifrs17,
    solvency,
    cashflows,
    contracts,
    journals,
    reports,
    auth,
    users,
    products,
    parties
)

api_router = APIRouter()

# Authentication
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])

# Core Insurance
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(parties.router, prefix="/parties", tags=["parties"])
api_router.include_router(quotes.router, prefix="/quotes", tags=["quotes"])
api_router.include_router(policies.router, prefix="/policies", tags=["policies"])
api_router.include_router(claims.router, prefix="/claims", tags=["claims"])

# IFRS17
api_router.include_router(contracts.router, prefix="/contracts", tags=["contracts"])
api_router.include_router(cashflows.router, prefix="/cashflows", tags=["cashflows"])
api_router.include_router(ifrs17.router, prefix="/ifrs17", tags=["ifrs17"])
api_router.include_router(journals.router, prefix="/journals", tags=["journals"])

# Regulatory
api_router.include_router(solvency.router, prefix="/solvency", tags=["solvency"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])