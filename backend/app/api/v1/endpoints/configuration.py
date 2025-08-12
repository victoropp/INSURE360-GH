"""
Configuration Module - System-wide settings and parameters
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

router = APIRouter()

# Configuration data store
system_config = {
    "transaction_types": [
        {
            "code": "PREM",
            "name": "Premium Collection",
            "category": "revenue",
            "default_debit": "1310",  # Premiums Receivable
            "default_credit": "4100",  # Insurance Revenue
            "requires_policy": True,
            "active": True
        },
        {
            "code": "CLM",
            "name": "Claim Payment",
            "category": "expense",
            "default_debit": "5110",  # Claims and Benefits Incurred
            "default_credit": "2130",  # Liability for Incurred Claims
            "requires_claim": True,
            "active": True
        },
        {
            "code": "COMM",
            "name": "Commission Payment",
            "category": "expense",
            "default_debit": "5210",  # Commission Expenses
            "default_credit": "1110",  # Cash at Bank - GHS
            "requires_agent": True,
            "active": True
        },
        {
            "code": "REIN",
            "name": "Reinsurance Transaction",
            "category": "reinsurance",
            "default_debit": "1400",  # Reinsurance Contract Assets
            "default_credit": "2100",  # Insurance Contract Liabilities
            "requires_treaty": True,
            "active": True
        },
        {
            "code": "INV",
            "name": "Investment Income",
            "category": "revenue",
            "default_debit": "1110",  # Cash at Bank - GHS
            "default_credit": "4300",  # Investment Income
            "requires_investment": False,
            "active": True
        },
        {
            "code": "EXP",
            "name": "Operating Expense",
            "category": "expense",
            "default_debit": "5400",  # Operating Expenses
            "default_credit": "1110",  # Cash at Bank - GHS
            "requires_approval": True,
            "active": True
        },
        {
            "code": "ADJ",
            "name": "Adjustment Entry",
            "category": "adjustment",
            "default_debit": None,
            "default_credit": None,
            "requires_approval": True,
            "active": True
        },
        {
            "code": "CSM",
            "name": "CSM Movement",
            "category": "ifrs17",
            "default_debit": "2110",  # CSM Liability
            "default_credit": "4110",  # CSM Release
            "ifrs17_specific": True,
            "active": True
        },
        {
            "code": "RA",
            "name": "Risk Adjustment",
            "category": "ifrs17",
            "default_debit": "2120",  # Risk Adjustment
            "default_credit": "5100",  # Insurance Service Expenses
            "ifrs17_specific": True,
            "active": True
        },
        {
            "code": "LC",
            "name": "Loss Component",
            "category": "ifrs17",
            "default_debit": "5100",  # Insurance Service Expenses
            "default_credit": "2130",  # Loss Component
            "ifrs17_specific": True,
            "active": True
        },
        {
            "code": "TAX",
            "name": "Tax Payment",
            "category": "tax",
            "default_debit": "5300",  # Tax Expense
            "default_credit": "1110",  # Cash at Bank - GHS
            "requires_approval": True,
            "active": True
        },
        {
            "code": "DIV",
            "name": "Dividend Payment",
            "category": "equity",
            "default_debit": "3200",  # Retained Earnings
            "default_credit": "1110",  # Cash at Bank - GHS
            "requires_board_approval": True,
            "active": True
        },
        {
            "code": "CAP",
            "name": "Capital Contribution",
            "category": "equity",
            "default_debit": "1110",  # Cash at Bank - GHS
            "default_credit": "3100",  # Share Capital
            "requires_board_approval": True,
            "active": True
        },
        {
            "code": "TRF",
            "name": "Internal Transfer",
            "category": "transfer",
            "default_debit": None,
            "default_credit": None,
            "internal_only": True,
            "active": True
        }
    ],
    "reference_patterns": {
        "journal_entry": "JE-{YYYY}{MM}{DD}-{SEQ:4}",
        "premium": "PREM-{YYYY}{MM}-{SEQ:5}",
        "claim": "CLM-{YYYY}-{SEQ:6}",
        "commission": "COMM-{YYYY}{MM}-{SEQ:4}",
        "reinsurance": "REIN-{YYYY}-{SEQ:4}",
        "adjustment": "ADJ-{YYYY}{MM}-{SEQ:3}",
        "reconciliation": "REC-{YYYY}{MM}-{ACCOUNT}-{SEQ:2}",
        "period_close": "CLOSE-{YYYY}{MM}-{TYPE}",
        "report": "RPT-{TYPE}-{YYYY}{MM}{DD}-{SEQ:3}"
    },
    "document_types": [
        {"code": "INV", "name": "Invoice", "required_for": ["PREM", "EXP"]},
        {"code": "RCT", "name": "Receipt", "required_for": ["PREM", "CLM"]},
        {"code": "PO", "name": "Purchase Order", "required_for": ["EXP"]},
        {"code": "CLM_FORM", "name": "Claim Form", "required_for": ["CLM"]},
        {"code": "POL", "name": "Policy Document", "required_for": ["PREM"]},
        {"code": "TREATY", "name": "Reinsurance Treaty", "required_for": ["REIN"]},
        {"code": "APPROVAL", "name": "Approval Document", "required_for": ["ADJ", "TAX", "DIV"]}
    ],
    "approval_matrix": {
        "0-10000": ["supervisor"],
        "10001-50000": ["manager"],
        "50001-100000": ["director"],
        "100001-500000": ["cfo"],
        "500001+": ["ceo", "board"]
    },
    "period_settings": {
        "fiscal_year_start": "01-01",
        "fiscal_year_end": "12-31",
        "period_lock_days": 5,
        "soft_close_deadline": 3,
        "hard_close_deadline": 10,
        "allow_future_dating": False,
        "max_backdate_days": 30
    }
}

# Reference sequence counters (in production, use database sequences)
reference_sequences = {}

@router.get("/transaction-types")
async def get_transaction_types(active_only: bool = True):
    """Get configured transaction types"""
    types = system_config["transaction_types"]
    if active_only:
        types = [t for t in types if t.get("active", True)]
    return {"transaction_types": types}

@router.post("/transaction-types")
async def add_transaction_type(transaction_type: Dict[str, Any]):
    """Add a new transaction type"""
    # Validate required fields
    if not transaction_type.get("code") or not transaction_type.get("name"):
        raise HTTPException(status_code=400, detail="Code and name are required")
    
    # Check if code already exists
    existing = [t for t in system_config["transaction_types"] if t["code"] == transaction_type["code"]]
    if existing:
        raise HTTPException(status_code=400, detail="Transaction type code already exists")
    
    system_config["transaction_types"].append(transaction_type)
    return {"message": "Transaction type added successfully", "transaction_type": transaction_type}

@router.put("/transaction-types/{code}")
async def update_transaction_type(code: str, updates: Dict[str, Any]):
    """Update a transaction type"""
    for i, t in enumerate(system_config["transaction_types"]):
        if t["code"] == code:
            system_config["transaction_types"][i].update(updates)
            return {"message": "Transaction type updated successfully"}
    
    raise HTTPException(status_code=404, detail="Transaction type not found")

@router.get("/reference/generate")
async def generate_reference(
    reference_type: str,
    account: Optional[str] = None,
    sub_type: Optional[str] = None
):
    """Generate a unique reference number based on pattern"""
    
    patterns = system_config["reference_patterns"]
    if reference_type not in patterns:
        raise HTTPException(status_code=400, detail="Invalid reference type")
    
    pattern = patterns[reference_type]
    now = datetime.now()
    
    # Get or initialize sequence
    seq_key = f"{reference_type}_{now.strftime('%Y%m')}"
    if seq_key not in reference_sequences:
        reference_sequences[seq_key] = 0
    reference_sequences[seq_key] += 1
    
    # Build reference
    reference = pattern
    reference = reference.replace("{YYYY}", now.strftime("%Y"))
    reference = reference.replace("{MM}", now.strftime("%m"))
    reference = reference.replace("{DD}", now.strftime("%d"))
    
    # Handle sequences with different lengths
    import re
    seq_matches = re.findall(r"\{SEQ:(\d+)\}", reference)
    for seq_len in seq_matches:
        reference = reference.replace(
            f"{{SEQ:{seq_len}}}",
            str(reference_sequences[seq_key]).zfill(int(seq_len))
        )
    
    # Special replacements
    if account:
        reference = reference.replace("{ACCOUNT}", account)
    if sub_type:
        reference = reference.replace("{TYPE}", sub_type)
    
    return {
        "reference": reference,
        "generated_at": now.isoformat(),
        "sequence": reference_sequences[seq_key]
    }

@router.get("/document-types")
async def get_document_types():
    """Get configured document types"""
    return {"document_types": system_config["document_types"]}

@router.get("/approval-matrix")
async def get_approval_matrix():
    """Get approval matrix configuration"""
    return {"approval_matrix": system_config["approval_matrix"]}

@router.get("/period-settings")
async def get_period_settings():
    """Get period management settings"""
    return {"settings": system_config["period_settings"]}

@router.put("/period-settings")
async def update_period_settings(settings: Dict[str, Any]):
    """Update period management settings"""
    system_config["period_settings"].update(settings)
    return {"message": "Period settings updated successfully", "settings": system_config["period_settings"]}

@router.get("/system-parameters")
async def get_system_parameters():
    """Get all system configuration parameters"""
    return {
        "transaction_types": system_config["transaction_types"],
        "reference_patterns": system_config["reference_patterns"],
        "document_types": system_config["document_types"],
        "approval_matrix": system_config["approval_matrix"],
        "period_settings": system_config["period_settings"]
    }

@router.get("/validation-rules")
async def get_validation_rules():
    """Get validation rules for transactions"""
    return {
        "rules": [
            {
                "rule_id": "BAL001",
                "name": "Transaction Balance",
                "description": "Total debits must equal total credits",
                "type": "mandatory",
                "applies_to": "all_transactions"
            },
            {
                "rule_id": "ACC001",
                "name": "Valid Account",
                "description": "All accounts must exist in Chart of Accounts",
                "type": "mandatory",
                "applies_to": "all_transactions"
            },
            {
                "rule_id": "PER001",
                "name": "Period Open",
                "description": "Transactions can only be posted to open periods",
                "type": "mandatory",
                "applies_to": "posting"
            },
            {
                "rule_id": "REF001",
                "name": "Unique Reference",
                "description": "Transaction references must be unique",
                "type": "mandatory",
                "applies_to": "all_transactions"
            },
            {
                "rule_id": "IFRS001",
                "name": "IFRS17 Compliance",
                "description": "Insurance transactions must have IFRS17 attributes",
                "type": "conditional",
                "applies_to": ["PREM", "CLM", "CSM", "RA", "LC"]
            },
            {
                "rule_id": "DOC001",
                "name": "Supporting Documents",
                "description": "Required documents must be attached",
                "type": "conditional",
                "applies_to": "configurable_by_type"
            }
        ]
    }