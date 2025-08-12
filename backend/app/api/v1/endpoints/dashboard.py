from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from datetime import datetime, date

router = APIRouter()

@router.get("/")
async def get_dashboard():
    """Get basic dashboard metrics"""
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

@router.get("/comprehensive")
async def get_comprehensive_dashboard():
    """Get comprehensive dashboard with full metrics"""
    return {
        "summary": {
            "total_premium_ghs": 15680000.00,
            "total_claims_ghs": 4230000.00,
            "net_income_ghs": 2450000.00,
            "total_assets": 45670000.00,
            "total_liabilities": 28900000.00,
            "total_equity": 16770000.00,
            "active_policies": 1189,
            "pending_claims": 23
        },
        "ifrs17": {
            "total_csm_balance": 2560000.00,
            "csm_released_ytd": 450000.00,
            "risk_adjustment": 890000.00,
            "loss_component": 125000.00,
            "insurance_revenue": 8230000.00,
            "insurance_service_expenses": 6890000.00,
            "insurance_finance_income": 234000.00,
            "onerous_contracts": 3
        },
        "solvency": {
            "solvency_ratio": 185.6,
            "mcr": 5000000.00,
            "scr": 12000000.00,
            "own_funds": 22320000.00,
            "tier1_capital": 18500000.00,
            "tier2_capital": 3820000.00,
            "free_surplus": 10320000.00
        },
        "portfolio": {
            "motor": {
                "policies": 456,
                "premium": 4500000.00,
                "claims": 1200000.00,
                "loss_ratio": 26.7
            },
            "health": {
                "policies": 389,
                "premium": 5600000.00,
                "claims": 1800000.00,
                "loss_ratio": 32.1
            },
            "life": {
                "policies": 234,
                "premium": 3400000.00,
                "claims": 890000.00,
                "loss_ratio": 26.2
            },
            "property": {
                "policies": 110,
                "premium": 2180000.00,
                "claims": 340000.00,
                "loss_ratio": 15.6
            }
        },
        "trends": {
            "premium_growth_yoy": 18.5,
            "claims_growth_yoy": 12.3,
            "policy_growth_yoy": 22.1,
            "customer_growth_yoy": 25.6,
            "retention_rate": 89.2,
            "acquisition_rate": 15.3
        },
        "operational_metrics": {
            "average_claim_settlement_days": 3.2,
            "quote_conversion_rate": 34.5,
            "policy_renewal_rate": 87.6,
            "customer_satisfaction_score": 4.3,
            "agent_productivity_index": 112.0,
            "digital_adoption_rate": 67.8
        },
        "financial_ratios": {
            "loss_ratio": 31.2,
            "expense_ratio": 24.8,
            "combined_ratio": 56.0,
            "investment_yield": 8.9,
            "roa": 12.3,
            "roe": 18.7,
            "debt_to_equity": 0.45,
            "current_ratio": 2.3
        }
    }

@router.get("/metrics")
async def get_dashboard_metrics():
    """Get dashboard metrics for display"""
    return {
        "activePolicies": 1189,
        "totalPremium": 15680000.00,
        "claimsRatio": 31.2,
        "solvencyRatio": 185.6,
        "csmBalance": 2560000.00,
        "riskAdjustment": 890000.00,
        "onerousContracts": 3
    }