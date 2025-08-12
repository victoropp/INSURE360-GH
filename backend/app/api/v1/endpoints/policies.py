from fastapi import APIRouter
from typing import List

router = APIRouter()

@router.get("/")
async def get_policies():
    return {
        "policies": [
            {
                "id": "1",
                "policy_number": "POL-2024-001",
                "customer_name": "John Doe",
                "product": "Motor Comprehensive",
                "premium": 2500.00,
                "sum_assured": 75000.00,
                "status": "active",
                "inception_date": "2024-01-01",
                "expiry_date": "2024-12-31"
            },
            {
                "id": "2", 
                "policy_number": "POL-2024-002",
                "customer_name": "Jane Smith",
                "product": "Property Fire",
                "premium": 1800.00,
                "sum_assured": 500000.00,
                "status": "active",
                "inception_date": "2024-01-15",
                "expiry_date": "2025-01-14"
            }
        ],
        "total": 2
    }

@router.get("/{policy_id}")
async def get_policy(policy_id: str):
    return {
        "id": policy_id,
        "policy_number": f"POL-2024-{policy_id.zfill(3)}",
        "customer_name": "Demo Customer",
        "product": "Motor Comprehensive",
        "premium": 2500.00,
        "sum_assured": 75000.00,
        "status": "active",
        "inception_date": "2024-01-01",
        "expiry_date": "2024-12-31",
        "details": {
            "vehicle_make": "Toyota",
            "vehicle_model": "Camry",
            "vehicle_year": 2022,
            "coverage": ["Comprehensive", "Third Party", "Fire & Theft"]
        }
    }