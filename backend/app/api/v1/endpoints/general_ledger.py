"""
General Ledger Module - IFRS17 Compliant
Full-featured GL system for insurance operations
"""

from fastapi import APIRouter, HTTPException, Query, Body, Depends
from typing import Dict, Any, List, Optional
from datetime import datetime, date, timedelta
from enum import Enum
import uuid
from decimal import Decimal
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from app.subledger_engine import ChartOfAccounts

router = APIRouter()

class TransactionType(str, Enum):
    PREMIUM = "premium"
    CLAIM = "claim"
    COMMISSION = "commission"
    REINSURANCE = "reinsurance"
    INVESTMENT = "investment"
    EXPENSE = "expense"
    ADJUSTMENT = "adjustment"
    IFRS17_CSM = "ifrs17_csm"
    IFRS17_RA = "ifrs17_risk_adjustment"
    IFRS17_LC = "ifrs17_loss_component"
    TAX = "tax"
    TRANSFER = "transfer"

class PostingStatus(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    POSTED = "posted"
    REVERSED = "reversed"
    REJECTED = "rejected"

class PeriodStatus(str, Enum):
    OPEN = "open"
    SOFT_CLOSE = "soft_close"
    HARD_CLOSE = "hard_close"
    ARCHIVED = "archived"

# In-memory storage (replace with database in production)
gl_transactions = []
gl_periods = []
gl_accounts = []
reconciliations = []
adjustments = []

# Initialize sample data
def init_gl_data():
    global gl_periods, gl_accounts
    
    # Initialize accounting periods
    gl_periods = [
        {
            "period_id": "2024-01",
            "period_name": "January 2024",
            "start_date": "2024-01-01",
            "end_date": "2024-01-31",
            "status": PeriodStatus.HARD_CLOSE,
            "closed_date": "2024-02-05",
            "closed_by": "system",
            "opening_balance": 5000000.00,
            "closing_balance": 5250000.00
        },
        {
            "period_id": "2024-02",
            "period_name": "February 2024",
            "start_date": "2024-02-01",
            "end_date": "2024-02-29",
            "status": PeriodStatus.HARD_CLOSE,
            "closed_date": "2024-03-05",
            "closed_by": "system",
            "opening_balance": 5250000.00,
            "closing_balance": 5450000.00
        },
        {
            "period_id": "2024-03",
            "period_name": "March 2024",
            "start_date": "2024-03-01",
            "end_date": "2024-03-31",
            "status": PeriodStatus.SOFT_CLOSE,
            "closed_date": None,
            "closed_by": None,
            "opening_balance": 5450000.00,
            "closing_balance": 5680000.00
        },
        {
            "period_id": "2024-04",
            "period_name": "April 2024",
            "start_date": "2024-04-01",
            "end_date": "2024-04-30",
            "status": PeriodStatus.OPEN,
            "closed_date": None,
            "closed_by": None,
            "opening_balance": 5680000.00,
            "closing_balance": None
        }
    ]
    
    # Initialize GL accounts from Chart of Accounts
    chart_accounts = ChartOfAccounts.get_ifrs17_chart()
    gl_accounts = []
    
    # Convert Chart of Accounts to GL format with initial balances
    for account in chart_accounts:
        # Map AccountType enum to string
        account_type_map = {
            "ASSET": "Asset",
            "LIABILITY": "Liability", 
            "EQUITY": "Equity",
            "REVENUE": "Revenue",
            "EXPENSE": "Expense"
        }
        
        # Set initial balances for demo purposes (in production, these would come from DB)
        initial_balance = 0.00
        if account.account_code == "1100":  # Cash
            initial_balance = 2500000.00
        elif account.account_code == "1200":  # Financial Assets
            initial_balance = 8500000.00
        elif account.account_code == "1300":  # Insurance Receivables
            initial_balance = 890000.00
        elif account.account_code == "1400":  # Reinsurance Contract Assets
            initial_balance = 450000.00
        elif account.account_code == "2100":  # Insurance Contract Liabilities
            initial_balance = 6800000.00
        elif account.account_code == "2110":  # CSM
            initial_balance = 2100000.00
        elif account.account_code == "2120":  # Risk Adjustment
            initial_balance = 450000.00
        elif account.account_code == "2115":  # Loss Component
            initial_balance = 120000.00
        elif account.account_code == "3100":  # Share Capital
            initial_balance = 3000000.00
        elif account.account_code == "3200":  # Retained Earnings
            initial_balance = 1500000.00
            
        gl_accounts.append({
            "code": account.account_code,
            "name": account.account_name,
            "type": account_type_map.get(account.account_type.name, account.account_type.name),
            "balance": initial_balance,
            "ifrs17_category": account.ifrs17_category,
            "is_control_account": account.is_control_account
        })

init_gl_data()

@router.get("/transactions")
async def get_gl_transactions(
    period: Optional[str] = Query(None, description="Filter by period (YYYY-MM)"),
    account: Optional[str] = Query(None, description="Filter by account code"),
    transaction_type: Optional[TransactionType] = Query(None, description="Filter by transaction type"),
    status: Optional[PostingStatus] = Query(None, description="Filter by posting status"),
    from_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    to_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    limit: int = Query(100, description="Maximum number of records"),
    offset: int = Query(0, description="Offset for pagination")
):
    """Get general ledger transactions with filtering"""
    
    filtered_transactions = gl_transactions.copy()
    
    # Apply filters
    if period:
        filtered_transactions = [t for t in filtered_transactions if t.get("period") == period]
    if account:
        filtered_transactions = [t for t in filtered_transactions 
                                if any(line.get("account_code") == account for line in t.get("lines", []))]
    if transaction_type:
        filtered_transactions = [t for t in filtered_transactions if t.get("transaction_type") == transaction_type]
    if status:
        filtered_transactions = [t for t in filtered_transactions if t.get("status") == status]
    if from_date:
        filtered_transactions = [t for t in filtered_transactions if t.get("transaction_date") >= from_date]
    if to_date:
        filtered_transactions = [t for t in filtered_transactions if t.get("transaction_date") <= to_date]
    
    # Apply pagination
    total = len(filtered_transactions)
    filtered_transactions = filtered_transactions[offset:offset + limit]
    
    return {
        "transactions": filtered_transactions,
        "total": total,
        "limit": limit,
        "offset": offset
    }

@router.post("/transactions")
async def create_gl_transaction(transaction: Dict[str, Any]):
    """Create a new GL transaction"""
    
    # Validate transaction
    if not transaction.get("lines"):
        raise HTTPException(status_code=400, detail="Transaction must have at least one line")
    
    # Check if balanced
    total_debits = sum(line.get("debit", 0) for line in transaction["lines"])
    total_credits = sum(line.get("credit", 0) for line in transaction["lines"])
    
    if abs(total_debits - total_credits) > 0.01:
        raise HTTPException(status_code=400, detail=f"Transaction not balanced. Debits: {total_debits}, Credits: {total_credits}")
    
    # Validate accounts exist
    for line in transaction["lines"]:
        account_exists = any(acc["code"] == line.get("account_code") for acc in gl_accounts)
        if not account_exists:
            raise HTTPException(status_code=400, detail=f"Account {line.get('account_code')} does not exist")
    
    # Create transaction
    new_transaction = {
        "transaction_id": str(uuid.uuid4()),
        "transaction_number": f"GL-{datetime.now().strftime('%Y%m%d')}-{len(gl_transactions) + 1:04d}",
        "transaction_date": transaction.get("transaction_date", datetime.now().isoformat()),
        "period": transaction.get("period", datetime.now().strftime("%Y-%m")),
        "transaction_type": transaction.get("transaction_type", TransactionType.ADJUSTMENT),
        "description": transaction.get("description"),
        "reference": transaction.get("reference"),
        "lines": transaction["lines"],
        "total_debits": total_debits,
        "total_credits": total_credits,
        "status": PostingStatus.DRAFT,
        "created_date": datetime.now().isoformat(),
        "created_by": transaction.get("created_by", "system"),
        "ifrs17_attributes": transaction.get("ifrs17_attributes", {}),
        "supporting_docs": transaction.get("supporting_docs", [])
    }
    
    gl_transactions.append(new_transaction)
    
    return {
        "message": "Transaction created successfully",
        "transaction": new_transaction
    }

@router.post("/transactions/{transaction_id}/post")
async def post_gl_transaction(transaction_id: str):
    """Post a GL transaction to the ledger"""
    
    # Find transaction
    transaction = next((t for t in gl_transactions if t["transaction_id"] == transaction_id), None)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    if transaction["status"] == PostingStatus.POSTED:
        raise HTTPException(status_code=400, detail="Transaction already posted")
    
    # Check period is open
    period = next((p for p in gl_periods if p["period_id"] == transaction["period"]), None)
    if not period or period["status"] not in [PeriodStatus.OPEN, PeriodStatus.SOFT_CLOSE]:
        raise HTTPException(status_code=400, detail="Period is closed for posting")
    
    # Update account balances
    for line in transaction["lines"]:
        account = next((acc for acc in gl_accounts if acc["code"] == line["account_code"]), None)
        if account:
            if line.get("debit", 0) > 0:
                if account["type"] in ["Asset", "Expense"]:
                    account["balance"] += line["debit"]
                else:
                    account["balance"] -= line["debit"]
            if line.get("credit", 0) > 0:
                if account["type"] in ["Liability", "Revenue", "Equity"]:
                    account["balance"] += line["credit"]
                else:
                    account["balance"] -= line["credit"]
    
    # Update transaction status
    transaction["status"] = PostingStatus.POSTED
    transaction["posted_date"] = datetime.now().isoformat()
    transaction["posted_by"] = "system"
    
    return {
        "message": "Transaction posted successfully",
        "transaction_id": transaction_id,
        "posted_date": transaction["posted_date"]
    }

@router.get("/periods")
async def get_accounting_periods():
    """Get all accounting periods"""
    return {
        "periods": gl_periods,
        "current_period": next((p["period_id"] for p in gl_periods if p["status"] == PeriodStatus.OPEN), None)
    }

@router.post("/periods/{period_id}/close")
async def close_accounting_period(
    period_id: str,
    close_type: str = Query("soft", description="soft or hard close")
):
    """Close an accounting period"""
    
    period = next((p for p in gl_periods if p["period_id"] == period_id), None)
    if not period:
        raise HTTPException(status_code=404, detail="Period not found")
    
    if period["status"] == PeriodStatus.HARD_CLOSE:
        raise HTTPException(status_code=400, detail="Period already closed")
    
    # Calculate closing balance
    period_transactions = [t for t in gl_transactions 
                          if t["period"] == period_id and t["status"] == PostingStatus.POSTED]
    
    total_debits = sum(t["total_debits"] for t in period_transactions)
    total_credits = sum(t["total_credits"] for t in period_transactions)
    
    period["closing_balance"] = period["opening_balance"] + (total_credits - total_debits)
    period["status"] = PeriodStatus.HARD_CLOSE if close_type == "hard" else PeriodStatus.SOFT_CLOSE
    period["closed_date"] = datetime.now().isoformat()
    period["closed_by"] = "system"
    
    # Open next period if hard close
    if close_type == "hard":
        next_period_date = datetime.strptime(period["end_date"], "%Y-%m-%d") + timedelta(days=1)
        next_period_id = next_period_date.strftime("%Y-%m")
        next_period = next((p for p in gl_periods if p["period_id"] == next_period_id), None)
        if next_period:
            next_period["opening_balance"] = period["closing_balance"]
    
    return {
        "message": f"Period {close_type} closed successfully",
        "period": period
    }

@router.get("/accounts")
async def get_gl_accounts(
    account_type: Optional[str] = Query(None, description="Filter by account type"),
    ifrs17_category: Optional[str] = Query(None, description="Filter by IFRS17 category")
):
    """Get general ledger accounts"""
    
    filtered_accounts = gl_accounts.copy()
    
    if account_type:
        filtered_accounts = [a for a in filtered_accounts if a["type"] == account_type]
    if ifrs17_category:
        filtered_accounts = [a for a in filtered_accounts if a.get("ifrs17_category") == ifrs17_category]
    
    return {
        "accounts": filtered_accounts,
        "total": len(filtered_accounts)
    }

@router.get("/accounts/{account_code}/ledger")
async def get_account_ledger(
    account_code: str,
    from_date: Optional[str] = Query(None),
    to_date: Optional[str] = Query(None)
):
    """Get ledger entries for a specific account"""
    
    account = next((acc for acc in gl_accounts if acc["code"] == account_code), None)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Get all transactions affecting this account
    account_transactions = []
    for transaction in gl_transactions:
        if transaction["status"] != PostingStatus.POSTED:
            continue
        
        for line in transaction["lines"]:
            if line["account_code"] == account_code:
                entry = {
                    "date": transaction["transaction_date"],
                    "transaction_number": transaction["transaction_number"],
                    "description": transaction["description"],
                    "reference": transaction["reference"],
                    "debit": line.get("debit", 0),
                    "credit": line.get("credit", 0),
                    "balance": 0  # Will be calculated
                }
                
                if from_date and entry["date"] < from_date:
                    continue
                if to_date and entry["date"] > to_date:
                    continue
                    
                account_transactions.append(entry)
    
    # Sort by date and calculate running balance
    account_transactions.sort(key=lambda x: x["date"])
    running_balance = account["balance"]
    
    for entry in account_transactions:
        if account["type"] in ["Asset", "Expense"]:
            running_balance += entry["debit"] - entry["credit"]
        else:
            running_balance += entry["credit"] - entry["debit"]
        entry["balance"] = running_balance
    
    return {
        "account": account,
        "entries": account_transactions,
        "opening_balance": account["balance"],
        "closing_balance": running_balance,
        "total_entries": len(account_transactions)
    }

@router.post("/reconciliations")
async def create_reconciliation(reconciliation: Dict[str, Any]):
    """Create a new reconciliation"""
    
    new_reconciliation = {
        "reconciliation_id": str(uuid.uuid4()),
        "account_code": reconciliation["account_code"],
        "period": reconciliation["period"],
        "gl_balance": reconciliation["gl_balance"],
        "statement_balance": reconciliation["statement_balance"],
        "difference": reconciliation["gl_balance"] - reconciliation["statement_balance"],
        "reconciling_items": reconciliation.get("reconciling_items", []),
        "status": "draft",
        "created_date": datetime.now().isoformat(),
        "created_by": reconciliation.get("created_by", "system")
    }
    
    reconciliations.append(new_reconciliation)
    
    return {
        "message": "Reconciliation created successfully",
        "reconciliation": new_reconciliation
    }

@router.get("/reconciliations")
async def get_reconciliations(
    account_code: Optional[str] = Query(None),
    period: Optional[str] = Query(None)
):
    """Get reconciliations"""
    
    filtered_reconciliations = reconciliations.copy()
    
    if account_code:
        filtered_reconciliations = [r for r in filtered_reconciliations if r["account_code"] == account_code]
    if period:
        filtered_reconciliations = [r for r in filtered_reconciliations if r["period"] == period]
    
    return {
        "reconciliations": filtered_reconciliations,
        "total": len(filtered_reconciliations)
    }

@router.post("/adjustments")
async def create_adjustment_entry(adjustment: Dict[str, Any]):
    """Create an adjustment entry"""
    
    # Create adjustment transaction
    adjustment_transaction = {
        "transaction_type": TransactionType.ADJUSTMENT,
        "description": f"Adjustment: {adjustment.get('reason', 'Manual adjustment')}",
        "reference": adjustment.get("reference"),
        "period": adjustment.get("period", datetime.now().strftime("%Y-%m")),
        "lines": adjustment["lines"],
        "ifrs17_attributes": {
            "adjustment_type": adjustment.get("adjustment_type"),
            "affects_csm": adjustment.get("affects_csm", False),
            "affects_ra": adjustment.get("affects_ra", False)
        }
    }
    
    # Create the transaction
    result = await create_gl_transaction(adjustment_transaction)
    
    # Store adjustment record
    new_adjustment = {
        "adjustment_id": str(uuid.uuid4()),
        "transaction_id": result["transaction"]["transaction_id"],
        "reason": adjustment.get("reason"),
        "adjustment_type": adjustment.get("adjustment_type"),
        "period": adjustment.get("period"),
        "created_date": datetime.now().isoformat(),
        "created_by": adjustment.get("created_by", "system"),
        "approved": False
    }
    
    adjustments.append(new_adjustment)
    
    return {
        "message": "Adjustment entry created successfully",
        "adjustment": new_adjustment,
        "transaction": result["transaction"]
    }

@router.get("/trial-balance")
async def get_trial_balance(
    period: Optional[str] = Query(None, description="Period (YYYY-MM)"),
    as_of_date: Optional[str] = Query(None, description="As of date (YYYY-MM-DD)")
):
    """Get trial balance"""
    
    trial_balance = []
    total_debits = 0
    total_credits = 0
    
    for account in gl_accounts:
        balance = account["balance"]
        
        # Determine debit or credit balance based on account type
        if account["type"] in ["Asset", "Expense"]:
            debit_balance = balance if balance > 0 else 0
            credit_balance = abs(balance) if balance < 0 else 0
        else:  # Liability, Revenue, Equity
            credit_balance = balance if balance > 0 else 0
            debit_balance = abs(balance) if balance < 0 else 0
        
        trial_balance.append({
            "account_code": account["code"],
            "account_name": account["name"],
            "account_type": account["type"],
            "ifrs17_category": account.get("ifrs17_category"),
            "debit_balance": debit_balance,
            "credit_balance": credit_balance
        })
        
        total_debits += debit_balance
        total_credits += credit_balance
    
    return {
        "period": period or datetime.now().strftime("%Y-%m"),
        "as_of_date": as_of_date or datetime.now().strftime("%Y-%m-%d"),
        "accounts": trial_balance,
        "total_debits": total_debits,
        "total_credits": total_credits,
        "is_balanced": abs(total_debits - total_credits) < 0.01,
        "difference": total_debits - total_credits
    }

@router.get("/reports/financial-statements")
async def get_financial_statements(
    period: str = Query(..., description="Period (YYYY-MM)"),
    statement_type: str = Query("all", description="income_statement, balance_sheet, cash_flow, equity_changes, or all")
):
    """Generate financial statements"""
    
    # Calculate Income Statement
    revenue_accounts = [a for a in gl_accounts if a["type"] == "Revenue"]
    expense_accounts = [a for a in gl_accounts if a["type"] == "Expense"]
    
    total_revenue = sum(a["balance"] for a in revenue_accounts)
    total_expenses = sum(a["balance"] for a in expense_accounts)
    net_income = total_revenue - total_expenses
    
    income_statement = {
        "period": period,
        "revenue": {
            "insurance_revenue": next((a["balance"] for a in revenue_accounts if a["code"] == "4100"), 0),
            "investment_income": next((a["balance"] for a in revenue_accounts if a["code"] == "4300"), 0),
            "csm_release": next((a["balance"] for a in revenue_accounts if a["code"] == "4110"), 0),
            "total": total_revenue
        },
        "expenses": {
            "insurance_service_expenses": next((a["balance"] for a in expense_accounts if a["code"] == "5100"), 0),
            "claims_incurred": next((a["balance"] for a in expense_accounts if a["code"] == "5110"), 0),
            "acquisition_costs": next((a["balance"] for a in expense_accounts if a["code"] == "5200"), 0),
            "operating_expenses": next((a["balance"] for a in expense_accounts if a["code"] == "5400"), 0),
            "total": total_expenses
        },
        "net_income": net_income
    }
    
    # Calculate Balance Sheet
    asset_accounts = [a for a in gl_accounts if a["type"] == "Asset"]
    liability_accounts = [a for a in gl_accounts if a["type"] == "Liability"]
    
    total_assets = sum(a["balance"] for a in asset_accounts)
    total_liabilities = sum(a["balance"] for a in liability_accounts)
    equity = total_assets - total_liabilities
    
    balance_sheet = {
        "as_of_date": datetime.now().strftime("%Y-%m-%d"),
        "assets": {
            "cash_and_equivalents": next((a["balance"] for a in asset_accounts if a["code"] == "1100"), 0),
            "investments": next((a["balance"] for a in asset_accounts if a["code"] == "1200"), 0),
            "insurance_receivables": next((a["balance"] for a in asset_accounts if a["code"] == "1300"), 0),
            "reinsurance_assets": next((a["balance"] for a in asset_accounts if a["code"] == "1400"), 0),
            "premium_receivables": next((a["balance"] for a in asset_accounts if a["code"] == "1310"), 0),
            "total": total_assets
        },
        "liabilities": {
            "insurance_contract_liabilities": next((a["balance"] for a in liability_accounts if a["code"] == "2100"), 0),
            "csm_liability": next((a["balance"] for a in liability_accounts if a["code"] == "2110"), 0),
            "risk_adjustment": next((a["balance"] for a in liability_accounts if a["code"] == "2120"), 0),
            "loss_component": next((a["balance"] for a in liability_accounts if a["code"] == "2115"), 0),
            "claims_payable": next((a["balance"] for a in liability_accounts if a["code"] == "2200"), 0),
            "total": total_liabilities
        },
        "equity": {
            "share_capital": 3000000.00,  # Simulated
            "retained_earnings": equity - 3000000.00,
            "total": equity
        }
    }
    
    # Calculate Cash Flow Statement
    cash_flow = {
        "period": period,
        "operating_activities": {
            "premiums_collected": 8500000.00,  # Simulated
            "claims_paid": -3200000.00,
            "commissions_paid": -650000.00,
            "operating_expenses_paid": -1200000.00,
            "investment_income_received": 320000.00,
            "net_cash_from_operations": 3770000.00
        },
        "investing_activities": {
            "purchase_of_investments": -2000000.00,
            "sale_of_investments": 500000.00,
            "purchase_of_fixed_assets": -150000.00,
            "net_cash_from_investing": -1650000.00
        },
        "financing_activities": {
            "capital_contributions": 0,
            "dividends_paid": -500000.00,
            "loan_proceeds": 0,
            "loan_repayments": -200000.00,
            "net_cash_from_financing": -700000.00
        },
        "net_change_in_cash": 1420000.00,
        "opening_cash_balance": 1080000.00,
        "closing_cash_balance": 2500000.00,
        "reconciliation": {
            "net_income": net_income,
            "adjustments": {
                "depreciation": 120000.00,
                "csm_movement": -210000.00,
                "risk_adjustment_change": 45000.00,
                "working_capital_changes": 250000.00
            },
            "cash_from_operations": 3770000.00
        }
    }
    
    # Calculate Statement of Changes in Equity
    equity_changes = {
        "period": period,
        "opening_balance": {
            "share_capital": 3000000.00,
            "retained_earnings": equity - 3000000.00 - net_income,
            "other_reserves": 0,
            "total": equity - net_income
        },
        "changes": {
            "net_income": net_income,
            "dividends_declared": -500000.00,
            "capital_contributions": 0,
            "other_comprehensive_income": 85000.00,
            "transfers_to_reserves": 0
        },
        "closing_balance": {
            "share_capital": 3000000.00,
            "retained_earnings": equity - 3000000.00,
            "other_reserves": 85000.00,
            "total": equity + 85000.00
        },
        "per_share_data": {
            "shares_outstanding": 1000000,
            "earnings_per_share": net_income / 1000000,
            "dividends_per_share": 0.50,
            "book_value_per_share": equity / 1000000
        }
    }
    
    if statement_type == "income_statement":
        return income_statement
    elif statement_type == "balance_sheet":
        return balance_sheet
    elif statement_type == "cash_flow":
        return cash_flow
    elif statement_type == "equity_changes":
        return equity_changes
    elif statement_type == "all":
        return {
            "income_statement": income_statement,
            "balance_sheet": balance_sheet,
            "cash_flow_statement": cash_flow,
            "statement_of_changes_in_equity": equity_changes,
            "generated_date": datetime.now().isoformat(),
            "period": period,
            "currency": "GHS"
        }
    else:
        raise HTTPException(status_code=400, detail="Invalid statement type")

@router.get("/analytics/kpis")
async def get_gl_kpis():
    """Get GL key performance indicators"""
    
    # Calculate KPIs
    total_transactions = len([t for t in gl_transactions if t["status"] == PostingStatus.POSTED])
    pending_approvals = len([t for t in gl_transactions if t["status"] == PostingStatus.PENDING_APPROVAL])
    
    # Get current period
    current_period = next((p for p in gl_periods if p["status"] == PeriodStatus.OPEN), None)
    
    # Calculate reconciliation rate
    total_accounts = len(gl_accounts)
    reconciled_accounts = len([r for r in reconciliations if r["status"] == "completed"])
    reconciliation_rate = (reconciled_accounts / total_accounts * 100) if total_accounts > 0 else 0
    
    return {
        "transaction_metrics": {
            "total_posted": total_transactions,
            "pending_approval": pending_approvals,
            "average_daily_transactions": total_transactions / 30,
            "automation_rate": 85.5  # Simulated
        },
        "period_metrics": {
            "current_period": current_period["period_id"] if current_period else None,
            "days_to_close": 3,  # Simulated
            "periods_closed_on_time": 95  # Percentage
        },
        "reconciliation_metrics": {
            "reconciliation_rate": reconciliation_rate,
            "outstanding_items": 12,  # Simulated
            "average_resolution_time": 2.5  # Days
        },
        "compliance_metrics": {
            "ifrs17_compliance_score": 98.5,
            "audit_readiness": 96.0,
            "control_effectiveness": 94.5
        }
    }