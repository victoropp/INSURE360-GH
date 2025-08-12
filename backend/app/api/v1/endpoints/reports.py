from fastapi import APIRouter
from typing import List

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_data():
    return {
        "summary": {
            "total_policies": 1247,
            "total_claims": 89,
            "total_premium_ytd": 12_450_000.00,
            "claims_ratio": 67.3,
            "expense_ratio": 28.5,
            "combined_ratio": 95.8
        },
        "ifrs17": {
            "total_csm": 2_560_000.00,
            "insurance_revenue_ytd": 8_230_000.00,
            "risk_adjustment": 450_000.00,
            "insurance_liability": 15_670_000.00
        },
        "solvency": {
            "solvency_ratio": 185.6,
            "status": "adequately_capitalized",
            "available_capital": 25_800_000.00,
            "required_capital": 13_900_000.00
        },
        "operational": {
            "new_policies_month": 156,
            "claims_reported_month": 23,
            "claims_settled_month": 19,
            "outstanding_claims": 67,
            "agent_count": 245
        }
    }

@router.get("/financial")  
async def get_financial_reports():
    return {
        "income_statement": {
            "insurance_revenue": 8_230_000.00,
            "insurance_service_expenses": 6_890_000.00,
            "net_insurance_result": 1_340_000.00,
            "investment_income": 560_000.00,
            "operating_expenses": 1_280_000.00,
            "profit_before_tax": 620_000.00
        },
        "balance_sheet": {
            "total_assets": 45_600_000.00,
            "insurance_contract_liabilities": 15_670_000.00,
            "reinsurance_assets": 3_200_000.00,
            "shareholders_equity": 18_500_000.00
        },
        "cash_flows": {
            "cash_from_operations": 2_340_000.00,
            "cash_from_investing": -890_000.00,
            "cash_from_financing": -450_000.00,
            "net_cash_flow": 1_000_000.00
        }
    }

@router.get("/regulatory")
async def get_regulatory_reports():
    return {
        "nic_returns": [
            {
                "form_type": "Non-Life-1",
                "period": "Q2-2024",
                "status": "submitted",
                "submission_date": "2024-07-31",
                "due_date": "2024-07-31"
            },
            {
                "form_type": "Solvency-1", 
                "period": "Q2-2024",
                "status": "submitted",
                "submission_date": "2024-07-30",
                "due_date": "2024-07-31"
            }
        ],
        "compliance_status": {
            "capital_adequacy": "compliant",
            "investment_guidelines": "compliant", 
            "governance_requirements": "compliant",
            "reporting_requirements": "compliant"
        }
    }