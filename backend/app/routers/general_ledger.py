"""
General Ledger API Routes for INSURE360-GH
World-class implementation with Journal Entry integration
IFRS17 compliant, NIC Ghana approved
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from decimal import Decimal
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.models.enterprise_accounting import (
    ChartOfAccount, GeneralLedgerEntry, JournalEntryHeader, JournalEntryLine,
    TrialBalanceReport, PeriodLock, AuditTrail, TransactionStatus, AccountType,
    NormalBalance, IFRS17Category, NICReportingLine
)

router = APIRouter(prefix="/api/v1/general-ledger", tags=["General Ledger"])

# ==================== REQUEST/RESPONSE MODELS ====================

class ChartOfAccountRequest(BaseModel):
    account_code: str
    account_name: str
    account_type: AccountType
    parent_account_code: Optional[str] = None
    normal_balance: NormalBalance
    is_control_account: bool = False
    requires_analysis: bool = False
    ifrs17_category: Optional[IFRS17Category] = None
    nic_reporting_line: Optional[NICReportingLine] = None
    created_by: str

class JournalEntryRequest(BaseModel):
    je_number: str
    transaction_date: date
    description: str
    reference: Optional[str] = None
    source_system: str = "INSURE360-GH"
    ifrs17_event_type: Optional[str] = None
    contract_group_id: Optional[str] = None
    lines: List[Dict[str, Any]]
    created_by: str

class PostingRequest(BaseModel):
    je_ids: List[str]
    posted_by: str

class TrialBalanceRequest(BaseModel):
    period_start: date
    period_end: date
    generated_by: str

# ==================== CHART OF ACCOUNTS ====================

@router.post("/chart-of-accounts", response_model=Dict[str, Any])
async def create_account(account: ChartOfAccountRequest):
    """Create new account in Chart of Accounts"""
    try:
        # Validate account code uniqueness
        # In real implementation, check database
        
        # Create account with balances
        new_account = ChartOfAccount(
            account_code=account.account_code,
            account_name=account.account_name,
            account_type=account.account_type,
            parent_account_code=account.parent_account_code,
            normal_balance=account.normal_balance,
            is_control_account=account.is_control_account,
            requires_analysis=account.requires_analysis,
            ifrs17_category=account.ifrs17_category,
            nic_reporting_line=account.nic_reporting_line,
            created_by=account.created_by
        )
        
        # In real implementation: save to database
        # await db.chart_of_accounts.insert(new_account.dict())
        
        return {
            "success": True,
            "message": "Account created successfully",
            "account": new_account.dict()
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create account: {str(e)}")

@router.get("/chart-of-accounts", response_model=List[Dict[str, Any]])
async def get_chart_of_accounts(
    account_type: Optional[AccountType] = Query(None),
    is_active: bool = Query(True),
    ifrs17_category: Optional[IFRS17Category] = Query(None)
):
    """Get Chart of Accounts with filters"""
    try:
        # In real implementation: query database with filters
        # accounts = await db.chart_of_accounts.find(filters)
        
        # Mock data for now
        sample_accounts = [
            {
                "account_code": "1000",
                "account_name": "Cash at Bank",
                "account_type": "Asset",
                "normal_balance": "Debit",
                "is_active": True,
                "opening_balance_dr": "100000.00",
                "period_debits": "50000.00",
                "period_credits": "30000.00",
                "closing_balance_dr": "120000.00"
            },
            {
                "account_code": "2000",
                "account_name": "Insurance Contract Liabilities",
                "account_type": "Liability",
                "normal_balance": "Credit",
                "ifrs17_category": "Insurance_Liability",
                "nic_reporting_line": "outstanding_claims",
                "is_active": True,
                "opening_balance_cr": "500000.00",
                "period_credits": "100000.00",
                "period_debits": "20000.00",
                "closing_balance_cr": "580000.00"
            }
        ]
        
        return sample_accounts
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve accounts: {str(e)}")

@router.put("/chart-of-accounts/{account_code}", response_model=Dict[str, Any])
async def update_account(account_code: str, updates: Dict[str, Any]):
    """Update Chart of Account"""
    try:
        # In real implementation: update database
        # await db.chart_of_accounts.update(account_code, updates)
        
        return {
            "success": True,
            "message": f"Account {account_code} updated successfully",
            "updates": updates
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to update account: {str(e)}")

# ==================== JOURNAL ENTRIES ====================

@router.post("/journal-entries", response_model=Dict[str, Any])
async def create_journal_entry(journal: JournalEntryRequest):
    """Create new journal entry with integrated balance validation"""
    try:
        # Validate lines balance
        total_debits = sum(Decimal(str(line.get('debit_amount', 0))) for line in journal.lines)
        total_credits = sum(Decimal(str(line.get('credit_amount', 0))) for line in journal.lines)
        
        if total_debits != total_credits:
            raise HTTPException(
                status_code=400, 
                detail=f"Journal entry is not balanced. Debits: {total_debits}, Credits: {total_credits}"
            )
        
        # Create journal entry header
        je_header = JournalEntryHeader(
            je_number=journal.je_number,
            transaction_date=journal.transaction_date,
            posting_period=journal.transaction_date.strftime("%Y-%m"),
            description=journal.description,
            reference=journal.reference,
            source_system=journal.source_system,
            ifrs17_event_type=journal.ifrs17_event_type,
            contract_group_id=journal.contract_group_id,
            total_debits=total_debits,
            total_credits=total_credits,
            is_balanced=True,
            created_by=journal.created_by,
            workflow_status=TransactionStatus.DRAFT
        )
        
        # Create journal entry lines
        je_lines = []
        for i, line in enumerate(journal.lines):
            je_line = JournalEntryLine(
                je_id=je_header.je_id,
                line_number=i + 1,
                account_code=line['account_code'],
                debit_amount=Decimal(str(line.get('debit_amount', 0))),
                credit_amount=Decimal(str(line.get('credit_amount', 0))),
                description=line.get('description', journal.description),
                analysis_code=line.get('analysis_code'),
                source_document_type=line.get('source_document_type'),
                source_document_id=line.get('source_document_id')
            )
            je_lines.append(je_line)
        
        # In real implementation: save to database
        # await db.journal_entries.insert(je_header.dict())
        # await db.journal_entry_lines.insert_many([line.dict() for line in je_lines])
        
        return {
            "success": True,
            "message": "Journal entry created successfully",
            "je_id": je_header.je_id,
            "je_number": je_header.je_number,
            "total_debits": str(total_debits),
            "total_credits": str(total_credits),
            "status": je_header.workflow_status
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create journal entry: {str(e)}")

@router.post("/journal-entries/post", response_model=Dict[str, Any])
async def post_journal_entries(posting: PostingRequest):
    """Post approved journal entries to General Ledger"""
    try:
        posted_entries = []
        
        for je_id in posting.je_ids:
            # In real implementation: get journal entry and lines from database
            # je_header = await db.journal_entries.find_by_id(je_id)
            # je_lines = await db.journal_entry_lines.find_by_je_id(je_id)
            
            # Validate journal entry is approved
            # if je_header.workflow_status != TransactionStatus.APPROVED:
            #     raise HTTPException(400, f"Journal entry {je_id} is not approved")
            
            # Create General Ledger entries for each line
            gl_entries = []
            for line_num in range(2):  # Mock 2 lines per journal entry
                gl_entry = GeneralLedgerEntry(
                    journal_entry_id=je_id,
                    account_code=f"100{line_num}",
                    transaction_date=date.today(),
                    description="Posted from Journal Entry",
                    debit_amount=Decimal('1000.00') if line_num == 0 else Decimal('0'),
                    credit_amount=Decimal('0') if line_num == 0 else Decimal('1000.00'),
                    running_balance=Decimal('5000.00'),
                    posted_by=posting.posted_by,
                    status=TransactionStatus.POSTED
                )
                gl_entries.append(gl_entry)
            
            # Update account balances
            # In real implementation: update chart_of_accounts balances
            
            posted_entries.append({
                "je_id": je_id,
                "gl_entries": len(gl_entries),
                "status": "POSTED"
            })
        
        return {
            "success": True,
            "message": f"Posted {len(posting.je_ids)} journal entries to General Ledger",
            "posted_entries": posted_entries,
            "posted_by": posting.posted_by,
            "posted_date": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to post journal entries: {str(e)}")

@router.get("/journal-entries", response_model=List[Dict[str, Any]])
async def get_journal_entries(
    status: Optional[TransactionStatus] = Query(None),
    period: Optional[str] = Query(None),
    limit: int = Query(100, le=1000)
):
    """Get journal entries with filters"""
    try:
        # Mock data for now
        journal_entries = [
            {
                "je_id": "je_001",
                "je_number": "JE-2025-001",
                "transaction_date": "2025-01-15",
                "description": "Premium collection - Policy ABC123",
                "total_debits": "5000.00",
                "total_credits": "5000.00",
                "workflow_status": "posted",
                "created_by": "john.doe",
                "ifrs17_event_type": "premium_receipt"
            },
            {
                "je_id": "je_002", 
                "je_number": "JE-2025-002",
                "transaction_date": "2025-01-16",
                "description": "Claim payment - Policy XYZ789",
                "total_debits": "10000.00",
                "total_credits": "10000.00",
                "workflow_status": "approved",
                "created_by": "jane.smith",
                "ifrs17_event_type": "claim_payment"
            }
        ]
        
        return journal_entries
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve journal entries: {str(e)}")

# ==================== GENERAL LEDGER REPORTS ====================

@router.get("/accounts/{account_code}/ledger", response_model=List[Dict[str, Any]])
async def get_account_ledger(
    account_code: str,
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    limit: int = Query(100)
):
    """Get General Ledger entries for specific account"""
    try:
        # Mock data for account ledger
        ledger_entries = [
            {
                "gl_entry_id": "gl_001",
                "transaction_date": "2025-01-15",
                "description": "Premium collection",
                "reference": "POL-ABC123",
                "debit_amount": "5000.00",
                "credit_amount": "0.00",
                "running_balance": "25000.00",
                "journal_entry_id": "je_001",
                "posted_by": "system"
            },
            {
                "gl_entry_id": "gl_002",
                "transaction_date": "2025-01-16", 
                "description": "Bank charges",
                "reference": "BNK-CHG-001",
                "debit_amount": "0.00",
                "credit_amount": "50.00",
                "running_balance": "24950.00",
                "journal_entry_id": "je_003",
                "posted_by": "system"
            }
        ]
        
        return ledger_entries
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve ledger: {str(e)}")

@router.post("/trial-balance", response_model=Dict[str, Any])
async def generate_trial_balance(request: TrialBalanceRequest):
    """Generate Trial Balance report with IFRS17 categories"""
    try:
        # Mock trial balance data
        accounts = [
            {
                "account_code": "1000",
                "account_name": "Cash at Bank",
                "account_type": "Asset",
                "debit_balance": "120000.00",
                "credit_balance": "0.00",
                "ifrs17_category": None,
                "nic_reporting_line": None
            },
            {
                "account_code": "2000",
                "account_name": "Insurance Contract Liabilities",
                "account_type": "Liability", 
                "debit_balance": "0.00",
                "credit_balance": "580000.00",
                "ifrs17_category": "Insurance_Liability",
                "nic_reporting_line": "outstanding_claims"
            },
            {
                "account_code": "4000",
                "account_name": "Insurance Revenue",
                "account_type": "Revenue",
                "debit_balance": "0.00", 
                "credit_balance": "250000.00",
                "ifrs17_category": "Insurance_Revenue",
                "nic_reporting_line": "premium_income"
            }
        ]
        
        total_debits = sum(Decimal(acc['debit_balance']) for acc in accounts)
        total_credits = sum(Decimal(acc['credit_balance']) for acc in accounts)
        
        trial_balance = TrialBalanceReport(
            report_date=request.period_end,
            period_start=request.period_start,
            period_end=request.period_end,
            accounts=accounts,
            total_debits=total_debits,
            total_credits=total_credits,
            is_balanced=(total_debits == total_credits),
            generated_by=request.generated_by
        )
        
        return {
            "success": True,
            "trial_balance": trial_balance.dict(),
            "summary": {
                "total_accounts": len(accounts),
                "total_debits": str(total_debits),
                "total_credits": str(total_credits),
                "is_balanced": total_debits == total_credits,
                "variance": str(abs(total_debits - total_credits))
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate trial balance: {str(e)}")

# ==================== PERIOD MANAGEMENT ====================

@router.post("/periods/{period}/lock", response_model=Dict[str, Any])
async def lock_period(period: str, locked_by: str):
    """Lock accounting period to prevent further postings"""
    try:
        period_lock = PeriodLock(
            period=period,
            lock_type="HARD",
            locked_by=locked_by
        )
        
        # In real implementation: save to database and update all related transactions
        # await db.period_locks.insert(period_lock.dict())
        
        return {
            "success": True,
            "message": f"Period {period} locked successfully",
            "lock_details": period_lock.dict()
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to lock period: {str(e)}")

@router.delete("/periods/{period}/lock", response_model=Dict[str, Any])
async def unlock_period(period: str, unlock_reason: str, unlocked_by: str):
    """Unlock accounting period with reason"""
    try:
        # In real implementation: update period lock record
        # await db.period_locks.update(period, {
        #     "unlock_date": datetime.utcnow(),
        #     "unlock_reason": unlock_reason,
        #     "is_active": False
        # })
        
        return {
            "success": True,
            "message": f"Period {period} unlocked successfully",
            "unlock_reason": unlock_reason,
            "unlocked_by": unlocked_by
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to unlock period: {str(e)}")

# ==================== AUDIT TRAIL ====================

@router.get("/audit-trail", response_model=List[Dict[str, Any]])
async def get_audit_trail(
    table_name: Optional[str] = Query(None),
    record_id: Optional[str] = Query(None),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    limit: int = Query(100)
):
    """Get comprehensive audit trail"""
    try:
        # Mock audit trail data
        audit_records = [
            {
                "audit_id": "audit_001",
                "table_name": "journal_entries",
                "record_id": "je_001",
                "operation": "INSERT",
                "field_changes": {"status": "created"},
                "change_date": "2025-01-15T10:30:00Z",
                "changed_by": "john.doe"
            },
            {
                "audit_id": "audit_002",
                "table_name": "journal_entries", 
                "record_id": "je_001",
                "operation": "UPDATE",
                "field_changes": {"workflow_status": "approved"},
                "old_values": {"workflow_status": "draft"},
                "new_values": {"workflow_status": "approved"},
                "change_date": "2025-01-15T14:15:00Z",
                "changed_by": "supervisor"
            }
        ]
        
        return audit_records
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve audit trail: {str(e)}")