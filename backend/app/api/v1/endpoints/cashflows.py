from fastapi import APIRouter
from typing import List

router = APIRouter()

@router.get("/")
async def get_cashflows():
    return {
        "cashflows": [
            {
                "id": "CF-001",
                "contract_group_id": "CG-MOTOR-2024-001",
                "policy_id": "POL-2024-001",
                "cashflow_date": "2024-01-01",
                "cashflow_type": "premium",
                "amount": 2500.00,
                "currency": "GHS",
                "actual": True
            },
            {
                "id": "CF-002",
                "contract_group_id": "CG-MOTOR-2024-001", 
                "policy_id": "POL-2024-001",
                "cashflow_date": "2024-07-15",
                "cashflow_type": "claims",
                "amount": -15000.00,
                "currency": "GHS",
                "actual": True
            }
        ],
        "total": 2
    }