from fastapi import APIRouter
from typing import List

router = APIRouter()

@router.get("/status")
async def get_solvency_status():
    return {
        "solvency_ratio": 185.6,
        "status": "adequately_capitalized", 
        "available_capital": 25_800_000.00,
        "required_capital": 13_900_000.00,
        "mcr": 10_425_000.00,
        "mcr_coverage": 247.4,
        "early_warnings": [],
        "last_updated": "2024-08-09T10:30:00Z",
        "next_calculation": "2024-09-09T10:30:00Z"
    }

@router.post("/calculate")
async def calculate_solvency(calculation_data: dict = {}):
    insurance_type = calculation_data.get("insurance_type", "non_life")
    
    if insurance_type == "life":
        return {
            "solvency_ratio": 165.2,
            "status": "adequately_capitalized",
            "available_capital": 45_600_000.00,
            "required_capital": 27_600_000.00,
            "risk_components": {
                "insurance_risk": 18_500_000.00,
                "market_risk": 6_200_000.00,
                "credit_risk": 2_100_000.00,
                "operational_risk": 800_000.00
            }
        }
    else:
        return {
            "solvency_ratio": 185.6,
            "status": "adequately_capitalized",
            "available_capital": 25_800_000.00, 
            "required_capital": 13_900_000.00,
            "risk_components": {
                "premium_risk": 8_500_000.00,
                "reserve_risk": 3_200_000.00,
                "market_risk": 1_800_000.00,
                "operational_risk": 400_000.00
            }
        }

@router.get("/board-report")
async def get_board_report():
    return {
        "report_date": "2024-08-09",
        "executive_summary": {
            "solvency_ratio": 185.6,
            "status": "adequately_capitalized",
            "trend": "stable",
            "key_actions": []
        },
        "capital_position": {
            "available_capital": 25_800_000.00,
            "required_capital": 13_900_000.00,
            "excess_capital": 11_900_000.00
        },
        "risk_profile": {
            "total_scr": 13_900_000.00,
            "premium_risk": 61.2,
            "reserve_risk": 23.0, 
            "market_risk": 12.9,
            "operational_risk": 2.9
        },
        "regulatory_compliance": {
            "above_mcr": True,
            "above_scr": True,
            "early_warning_triggers": []
        }
    }