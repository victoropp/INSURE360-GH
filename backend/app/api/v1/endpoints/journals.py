from fastapi import APIRouter, HTTPException
from typing import List, Optional
from datetime import datetime

router = APIRouter()

@router.get("/")
async def get_journal_entries():
    return {
        "journal_entries": [
            {
                "id": "JE-2024-001",
                "journal_number": "JE-2024-001",
                "date": "2024-08-09",
                "type": "IFRS17_MEASUREMENT",
                "description": "IFRS17 Monthly Measurement - Motor Portfolio",
                "total_debit": 25600.00,
                "total_credit": 25600.00,
                "status": "posted",
                "lines": [
                    {
                        "account_code": "2110",
                        "account_name": "CSM Liability",
                        "debit": 0.00,
                        "credit": 15600.00
                    },
                    {
                        "account_code": "4110", 
                        "account_name": "Insurance Revenue",
                        "debit": 15600.00,
                        "credit": 0.00
                    }
                ]
            }
        ],
        "total": 1
    }

@router.post("/")
async def create_journal_entry(journal_data: dict):
    return {
        "journal_id": "JE-2024-002",
        "status": "created",
        "message": "Journal entry created successfully"
    }

@router.get("/entries")
async def get_journal_entries_list():
    """Get all journal entries"""
    return [
        {
            "id": "JE-2024-001",
            "entry_number": "JE001",
            "entry_date": "2024-08-09",
            "description": "Premium collection",
            "status": "posted",
            "total_debits": 50000.0,
            "total_credits": 50000.0,
            "is_balanced": True,
            "lines": [
                {
                    "account_code": "1100",
                    "account_name": "Cash",
                    "debit_amount": 50000.0,
                    "credit_amount": 0.0
                },
                {
                    "account_code": "4100",
                    "account_name": "Insurance Revenue",
                    "debit_amount": 0.0,
                    "credit_amount": 50000.0
                }
            ]
        }
    ]

@router.get("/general-ledger")
async def get_general_ledger():
    """Get general ledger entries"""
    return [
        {
            "id": "GL-2024-001",
            "account_code": "1100",
            "account_name": "Cash and Cash Equivalents",
            "entry_date": "2024-08-09",
            "description": "Premium collection",
            "debit_amount": 50000.0,
            "credit_amount": 0.0,
            "balance": 50000.0,
            "journal_entry_id": "JE-2024-001"
        }
    ]

@router.get("/trial-balance")
async def get_trial_balance():
    """Get trial balance"""
    return {
        "accounts": [
            {
                "account_code": "1100",
                "account_name": "Cash and Cash Equivalents",
                "account_type": "Asset",
                "debit_balance": 500000.0,
                "credit_balance": 0.0
            },
            {
                "account_code": "2100",
                "account_name": "Insurance Contract Liabilities",
                "account_type": "Liability",
                "debit_balance": 0.0,
                "credit_balance": 350000.0
            },
            {
                "account_code": "3100",
                "account_name": "Share Capital",
                "account_type": "Equity",
                "debit_balance": 0.0,
                "credit_balance": 100000.0
            },
            {
                "account_code": "4100",
                "account_name": "Insurance Revenue",
                "account_type": "Revenue",
                "debit_balance": 0.0,
                "credit_balance": 75000.0
            },
            {
                "account_code": "5100",
                "account_name": "Insurance Service Expenses",
                "account_type": "Expense",
                "debit_balance": 25000.0,
                "credit_balance": 0.0
            }
        ],
        "total_debits": 525000.0,
        "total_credits": 525000.0,
        "is_balanced": True
    }

@router.post("/entries")
async def create_journal_entry_v2(entry: dict):
    """Create a new journal entry"""
    return {
        "id": f"JE-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "entry_number": f"JE{datetime.now().strftime('%H%M%S')}",
        **entry,
        "status": "draft",
        "created_date": datetime.now().isoformat()
    }

@router.post("/entries/{entry_id}/post")
async def post_journal_entry(entry_id: str):
    """Post a journal entry"""
    return {
        "status": "posted",
        "entry_id": entry_id,
        "posted_date": datetime.now().isoformat(),
        "message": "Journal entry posted successfully"
    }