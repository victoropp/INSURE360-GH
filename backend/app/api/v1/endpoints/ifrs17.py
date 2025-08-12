from typing import List, Optional, Dict
from datetime import date
from fastapi import APIRouter, HTTPException
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/measurements/run")
async def run_ifrs17_measurement(request: dict):
    """Run IFRS 17 measurement for a period"""
    
    contract_group_id = request.get("contract_group_id", "CG-DEMO-001")
    model = request.get("model", "PAA")
    
    # Return demo measurement result
    return {
        "measurement_id": "MEAS-2024-001",
        "contract_group_id": contract_group_id,
        "model": model,
        "period": f"2024-08-01 to 2024-08-31",
        "lrc": 150000.0 if model == "PAA" else None,
        "lic": 75000.0 if model == "PAA" else None,
        "total_liability": 225000.0,
        "components": {
            "fulfillment_cashflows": 180000.0,
            "risk_adjustment": 25000.0,
            "csm": 20000.0 if model != "PAA" else 0.0,
            "loss_component": 0.0
        }
    }

@router.post("/csm/initialize")
async def initialize_csm(contract_group_id: str, valuation_date: str = "2024-08-09"):
    """Initialize CSM for a contract group at initial recognition"""
    
    return {
        "id": "CSM-2024-001",
        "contract_group_id": contract_group_id,
        "reporting_date": valuation_date,
        "opening_csm": 0.0,
        "closing_csm": 50000.0,
        "interest_accretion": 0.0,
        "services_provided": 0.0,
        "experience_adjustment": 0.0,
        "assumption_changes": 0.0,
        "loss_component": 0.0,
        "coverage_units_current": 12.0,
        "coverage_units_remaining": 12.0
    }

@router.post("/csm/rollforward") 
async def rollforward_csm(request: dict):
    """Perform CSM rollforward for a reporting period"""
    
    contract_group_id = request.get("contract_group_id")
    reporting_date = request.get("reporting_date", "2024-08-09")
    
    return {
        "id": "CSM-2024-002",
        "contract_group_id": contract_group_id,
        "reporting_date": reporting_date,
        "opening_csm": 50000.0,
        "closing_csm": 47500.0,
        "interest_accretion": 2000.0,
        "services_provided": 4500.0,
        "experience_adjustment": 0.0,
        "assumption_changes": 0.0,
        "loss_component": 0.0,
        "coverage_units_current": 11.0,
        "coverage_units_remaining": 11.0
    }

@router.post("/groups/create")
async def create_contract_groups(request: dict):
    """Create contract groups from policies"""
    
    policy_ids = request.get("policy_ids", [])
    assessment_date = request.get("assessment_date", "2024-08-09")
    
    return [
        {
            "id": "CG-MOTOR-2024-001",
            "group_code": "MOTOR-2024-NON-ONEROUS",
            "portfolio_id": "MOTOR-PORTFOLIO",
            "annual_cohort_year": 2024,
            "onerous_flag": "non_onerous",
            "ifrs17_model": "PAA",
            "policies_count": len(policy_ids) if policy_ids else 5
        }
    ]

@router.get("/measurements/{group_id}/history")
async def get_measurement_history(group_id: str):
    """Get measurement history for a contract group"""
    
    return [
        {
            "reporting_date": "2024-08-31",
            "opening_csm": 50000.0,
            "closing_csm": 47500.0,
            "interest_accretion": 2000.0,
            "services_provided": 4500.0,
            "experience_adjustment": 0.0,
            "assumption_changes": 0.0,
            "loss_component": 0.0
        },
        {
            "reporting_date": "2024-07-31",
            "opening_csm": 52000.0,
            "closing_csm": 50000.0,
            "interest_accretion": 2080.0,
            "services_provided": 4080.0,
            "experience_adjustment": 0.0,
            "assumption_changes": 0.0,
            "loss_component": 0.0
        }
    ]

@router.get("/disclosures")
async def get_ifrs17_disclosures():
    """Generate IFRS 17 disclosure tables"""
    
    return {
        "reconciliation_of_insurance_contract_liabilities": {
            "opening_balance": 15670000.0,
            "changes_in_estimates": {
                "csi_adjustments": 125000.0,
                "experience_adjustments": -89000.0,
                "assumption_changes": 67000.0
            },
            "insurance_revenue": -2340000.0,
            "insurance_service_expenses": 1890000.0,
            "investment_component": 45000.0,
            "closing_balance": 15368000.0
        },
        "csm_rollforward": {
            "opening_csm": 2560000.0,
            "csm_on_initial_recognition": 234000.0,
            "changes_related_to_current_service": -456000.0,
            "changes_related_to_future_service": 123000.0,
            "effect_of_changes_in_nonfin_assumptions": 67000.0,
            "closing_csm": 2528000.0
        },
        "amounts_recognized_in_profit_or_loss": {
            "insurance_revenue": 8230000.0,
            "insurance_service_expenses": 6890000.0,
            "net_insurance_result": 1340000.0,
            "insurance_finance_expenses": 234000.0,
            "net_income": 1106000.0
        }
    }