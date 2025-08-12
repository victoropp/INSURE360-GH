from fastapi import APIRouter
from typing import List

router = APIRouter()

@router.get("/")
async def get_contracts():
    return {
        "contract_groups": [
            {
                "id": "CG-MOTOR-2024-001",
                "portfolio": "Motor Insurance",
                "annual_cohort": 2024,
                "onerous_flag": False,
                "contract_count": 156,
                "total_premium": 387500.00,
                "ifrs17_model": "PAA"
            },
            {
                "id": "CG-LIFE-2024-001", 
                "portfolio": "Life Insurance",
                "annual_cohort": 2024,
                "onerous_flag": False,
                "contract_count": 89,
                "total_premium": 567800.00,
                "ifrs17_model": "GMM"
            }
        ],
        "total": 2
    }

@router.get("/{contract_id}")
async def get_contract(contract_id: str):
    return {
        "id": contract_id,
        "portfolio": "Motor Insurance",
        "annual_cohort": 2024,
        "onerous_flag": False,
        "contract_count": 156,
        "total_premium": 387500.00,
        "ifrs17_model": "PAA",
        "measurement_date": "2024-08-09",
        "csm_balance": 25600.00,
        "risk_adjustment": 12300.00,
        "total_liability": 295400.00
    }