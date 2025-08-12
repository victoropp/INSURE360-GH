from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from datetime import datetime, date

router = APIRouter()

@router.get("/journal-entries")
async def get_journal_entries():
    """Get all subledger journal entries"""
    return {
        "journal_entries": [
            {
                "id": "SL-JE-2024-001",
                "entry_date": "2024-08-09",
                "description": "Motor Premium Collection - Policy POL-2024-1001",
                "reference": "POL-2024-1001",
                "total_debit": 2500.00,
                "total_credit": 2500.00,
                "status": "posted",
                "lines": [
                    {
                        "account_code": "1101",
                        "account_name": "Bank Account - MTN MoMo",
                        "debit": 2500.00,
                        "credit": 0.00,
                        "description": "Premium received via Mobile Money"
                    },
                    {
                        "account_code": "4101",
                        "account_name": "Motor Insurance Premium",
                        "debit": 0.00,
                        "credit": 2500.00,
                        "description": "Motor comprehensive premium"
                    }
                ]
            },
            {
                "id": "SL-JE-2024-002",
                "entry_date": "2024-08-09",
                "description": "Claim Payment - CLM-2024-2001",
                "reference": "CLM-2024-2001",
                "total_debit": 15000.00,
                "total_credit": 15000.00,
                "status": "posted",
                "lines": [
                    {
                        "account_code": "5101",
                        "account_name": "Claims Expense - Motor",
                        "debit": 15000.00,
                        "credit": 0.00,
                        "description": "Motor accident claim payment"
                    },
                    {
                        "account_code": "2201",
                        "account_name": "Claims Payable",
                        "debit": 0.00,
                        "credit": 15000.00,
                        "description": "Claim liability"
                    }
                ]
            },
            {
                "id": "SL-JE-2024-003",
                "entry_date": "2024-08-09",
                "description": "IFRS17 CSM Release - Monthly",
                "reference": "IFRS17-2024-08",
                "total_debit": 4500.00,
                "total_credit": 4500.00,
                "status": "posted",
                "lines": [
                    {
                        "account_code": "2110",
                        "account_name": "CSM Liability",
                        "debit": 4500.00,
                        "credit": 0.00,
                        "description": "CSM release for services provided"
                    },
                    {
                        "account_code": "4110",
                        "account_name": "Insurance Revenue - IFRS17",
                        "debit": 0.00,
                        "credit": 4500.00,
                        "description": "Revenue recognition under IFRS17"
                    }
                ]
            }
        ],
        "total_count": 3
    }

@router.get("/trial-balance")
async def get_trial_balance():
    """Get subledger trial balance"""
    return {
        "trial_balance": [
            {
                "account_code": "1100",
                "account_name": "Cash and Cash Equivalents",
                "account_type": "Asset",
                "opening_balance_dr": 450000.00,
                "opening_balance_cr": 0.00,
                "period_debits": 125000.00,
                "period_credits": 75000.00,
                "closing_balance_dr": 500000.00,
                "closing_balance_cr": 0.00
            },
            {
                "account_code": "1101",
                "account_name": "Bank Account - MTN MoMo",
                "account_type": "Asset",
                "opening_balance_dr": 180000.00,
                "opening_balance_cr": 0.00,
                "period_debits": 95000.00,
                "period_credits": 45000.00,
                "closing_balance_dr": 230000.00,
                "closing_balance_cr": 0.00
            },
            {
                "account_code": "1200",
                "account_name": "Investments",
                "account_type": "Asset",
                "opening_balance_dr": 1200000.00,
                "opening_balance_cr": 0.00,
                "period_debits": 200000.00,
                "period_credits": 50000.00,
                "closing_balance_dr": 1350000.00,
                "closing_balance_cr": 0.00
            },
            {
                "account_code": "1300",
                "account_name": "Insurance Contract Assets",
                "account_type": "Asset",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 0.00,
                "period_debits": 85000.00,
                "period_credits": 35000.00,
                "closing_balance_dr": 50000.00,
                "closing_balance_cr": 0.00
            },
            {
                "account_code": "2100",
                "account_name": "Insurance Contract Liabilities",
                "account_type": "Liability",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 320000.00,
                "period_debits": 45000.00,
                "period_credits": 75000.00,
                "closing_balance_dr": 0.00,
                "closing_balance_cr": 350000.00
            },
            {
                "account_code": "2110",
                "account_name": "CSM Liability",
                "account_type": "Liability",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 250000.00,
                "period_debits": 4500.00,
                "period_credits": 14500.00,
                "closing_balance_dr": 0.00,
                "closing_balance_cr": 260000.00
            },
            {
                "account_code": "2200",
                "account_name": "Accounts Payable",
                "account_type": "Liability",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 85000.00,
                "period_debits": 25000.00,
                "period_credits": 30000.00,
                "closing_balance_dr": 0.00,
                "closing_balance_cr": 90000.00
            },
            {
                "account_code": "3100",
                "account_name": "Share Capital",
                "account_type": "Equity",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 1000000.00,
                "period_debits": 0.00,
                "period_credits": 0.00,
                "closing_balance_dr": 0.00,
                "closing_balance_cr": 1000000.00
            },
            {
                "account_code": "3200",
                "account_name": "Retained Earnings",
                "account_type": "Equity",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 380000.00,
                "period_debits": 0.00,
                "period_credits": 75000.00,
                "closing_balance_dr": 0.00,
                "closing_balance_cr": 455000.00
            },
            {
                "account_code": "4100",
                "account_name": "Insurance Revenue",
                "account_type": "Revenue",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 0.00,
                "period_debits": 0.00,
                "period_credits": 285000.00,
                "closing_balance_dr": 0.00,
                "closing_balance_cr": 285000.00
            },
            {
                "account_code": "4110",
                "account_name": "Insurance Revenue - IFRS17",
                "account_type": "Revenue",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 0.00,
                "period_debits": 0.00,
                "period_credits": 4500.00,
                "closing_balance_dr": 0.00,
                "closing_balance_cr": 4500.00
            },
            {
                "account_code": "5100",
                "account_name": "Insurance Service Expenses",
                "account_type": "Expense",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 0.00,
                "period_debits": 165000.00,
                "period_credits": 0.00,
                "closing_balance_dr": 165000.00,
                "closing_balance_cr": 0.00
            },
            {
                "account_code": "5200",
                "account_name": "Operating Expenses",
                "account_type": "Expense",
                "opening_balance_dr": 0.00,
                "opening_balance_cr": 0.00,
                "period_debits": 89500.00,
                "period_credits": 0.00,
                "closing_balance_dr": 89500.00,
                "closing_balance_cr": 0.00
            }
        ],
        "totals": {
            "total_debits": 2384500.00,
            "total_credits": 2384500.00,
            "is_balanced": True,
            "period": "2024-08",
            "as_of_date": "2024-08-31"
        }
    }

@router.post("/journal-entries")
async def create_journal_entry(entry: Dict[str, Any]):
    """Create a new subledger journal entry"""
    return {
        "id": f"SL-JE-{datetime.now().strftime('%Y-%m-%d-%H%M%S')}",
        "status": "created",
        "message": "Subledger journal entry created successfully",
        **entry
    }

@router.get("/accounts/{account_code}/ledger")
async def get_account_ledger(account_code: str):
    """Get ledger entries for a specific account"""
    return {
        "account_code": account_code,
        "account_name": "Sample Account",
        "entries": [
            {
                "date": "2024-08-01",
                "description": "Opening Balance",
                "reference": "OB-2024",
                "debit": 0.00,
                "credit": 0.00,
                "balance": 100000.00
            },
            {
                "date": "2024-08-05",
                "description": "Premium Collection",
                "reference": "JE-2024-001",
                "debit": 25000.00,
                "credit": 0.00,
                "balance": 125000.00
            }
        ]
    }