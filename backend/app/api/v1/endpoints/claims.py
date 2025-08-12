from fastapi import APIRouter
from typing import List

router = APIRouter()

@router.get("/")
async def get_claims():
    return {
        "claims": [
            {
                "id": "1",
                "claim_number": "CLM-2024-001",
                "policy_number": "POL-2024-001",
                "customer_name": "John Doe",
                "loss_date": "2024-07-15",
                "reported_date": "2024-07-16",
                "claim_amount": 15000.00,
                "reserve_amount": 18000.00,
                "status": "investigating",
                "description": "Motor vehicle accident - front end damage"
            },
            {
                "id": "2",
                "claim_number": "CLM-2024-002", 
                "policy_number": "POL-2024-002",
                "customer_name": "Jane Smith",
                "loss_date": "2024-06-20",
                "reported_date": "2024-06-20",
                "claim_amount": 25000.00,
                "reserve_amount": 25000.00,
                "status": "approved",
                "description": "Fire damage to residential property"
            }
        ],
        "total": 2
    }

@router.post("/report")
async def report_claim(claim_data: dict):
    return {
        "claim_id": "CLM-2024-003",
        "claim_number": "CLM-2024-003",
        "status": "reported",
        "message": "Claim has been successfully reported and assigned for investigation"
    }

@router.get("/{claim_id}")
async def get_claim(claim_id: str):
    return {
        "id": claim_id,
        "claim_number": f"CLM-2024-{claim_id.zfill(3)}",
        "policy_number": "POL-2024-001",
        "customer_name": "Demo Customer",
        "loss_date": "2024-07-15",
        "reported_date": "2024-07-16",
        "claim_amount": 15000.00,
        "reserve_amount": 18000.00,
        "status": "investigating",
        "description": "Demo claim for testing",
        "timeline": [
            {"date": "2024-07-16", "action": "Claim reported", "user": "Customer"},
            {"date": "2024-07-16", "action": "Claim registered", "user": "System"},
            {"date": "2024-07-17", "action": "Investigation assigned", "user": "Claims Manager"}
        ]
    }