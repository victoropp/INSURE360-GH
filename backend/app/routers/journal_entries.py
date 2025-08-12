"""
Journal Entry API Routes for Double-Entry Bookkeeping
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

from app.models.journal_entry import (
    JournalEntry, JournalEntryLine, JournalEntryStatus,
    GeneralLedgerEntry, TrialBalance, TrialBalanceReport,
    PostJournalEntryRequest, PostJournalEntryResponse,
    ValidationResult
)
from app.models.accounting_models import Account

router = APIRouter(prefix="/api/v1/journal", tags=["Journal Entries"])

# In-memory storage (replace with database in production)
journal_entries: Dict[str, JournalEntry] = {}
general_ledger: List[GeneralLedgerEntry] = []
accounts_db: Dict[str, Account] = {}
entry_counter = 1

def get_next_entry_number() -> str:
    """Generate next journal entry number"""
    global entry_counter
    entry_num = f"JE{str(entry_counter).zfill(6)}"
    entry_counter += 1
    return entry_num

def validate_journal_entry(entry: JournalEntry) -> ValidationResult:
    """Validate journal entry before saving"""
    errors = []
    warnings = []
    
    # Check if balanced
    if not entry.is_balanced:
        errors.append(f"Entry is not balanced. Debits: {entry.total_debits}, Credits: {entry.total_credits}")
    
    # Check if amounts are positive
    if entry.total_debits <= 0:
        errors.append("Journal entry must have positive amounts")
    
    # Check if all accounts exist
    for line in entry.lines:
        if line.account_code not in accounts_db:
            errors.append(f"Account {line.account_code} does not exist")
        else:
            account = accounts_db[line.account_code]
            if not account.is_active:
                warnings.append(f"Account {line.account_code} is inactive")
    
    # Check for duplicate account codes in same entry
    account_codes = [line.account_code for line in entry.lines]
    if len(account_codes) != len(set(account_codes)):
        warnings.append("Same account used multiple times in entry")
    
    return ValidationResult(
        is_valid=len(errors) == 0,
        errors=errors,
        warnings=warnings
    )

@router.post("/entries", response_model=JournalEntry)
async def create_journal_entry(entry: JournalEntry) -> JournalEntry:
    """Create a new journal entry (draft status)"""
    
    # Validate entry
    validation = validate_journal_entry(entry)
    if not validation.is_valid:
        raise HTTPException(status_code=400, detail=validation.errors)
    
    # Generate IDs and timestamps
    entry.id = str(uuid.uuid4())
    entry.entry_number = get_next_entry_number()
    entry.created_date = datetime.now().isoformat()
    
    # Calculate totals
    entry.total_debits = sum(line.debit_amount for line in entry.lines)
    entry.total_credits = sum(line.credit_amount for line in entry.lines)
    entry.is_balanced = abs(entry.total_debits - entry.total_credits) < 0.01
    
    # Save to storage
    journal_entries[entry.id] = entry
    
    return entry

@router.get("/entries", response_model=List[JournalEntry])
async def get_journal_entries(
    status: Optional[JournalEntryStatus] = None,
    limit: int = 100
) -> List[JournalEntry]:
    """Get all journal entries"""
    entries = list(journal_entries.values())
    
    if status:
        entries = [e for e in entries if e.status == status]
    
    # Sort by created date descending
    entries.sort(key=lambda x: x.created_date or "", reverse=True)
    
    return entries[:limit]

@router.get("/entries/{entry_id}", response_model=JournalEntry)
async def get_journal_entry(entry_id: str) -> JournalEntry:
    """Get a specific journal entry"""
    if entry_id not in journal_entries:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    return journal_entries[entry_id]

@router.post("/entries/{entry_id}/post", response_model=PostJournalEntryResponse)
async def post_journal_entry(
    entry_id: str,
    request: PostJournalEntryRequest
) -> PostJournalEntryResponse:
    """Post a journal entry (affects account balances)"""
    
    if entry_id not in journal_entries:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    
    entry = journal_entries[entry_id]
    
    # Check if can post
    can_post, message = entry.can_post()
    if not can_post:
        return PostJournalEntryResponse(success=False, message=message)
    
    # Create general ledger entries
    gl_entries = []
    posted_date = datetime.now().isoformat()
    
    for line in entry.lines:
        if line.account_code in accounts_db:
            account = accounts_db[line.account_code]
            
            # Update account balances
            account.period_debits += line.debit_amount
            account.period_credits += line.credit_amount
            
            # Calculate closing balance based on normal balance
            if account.normal_balance == "Debit":
                account.closing_balance_dr = (
                    account.opening_balance_dr + 
                    account.period_debits - 
                    account.period_credits
                )
                account.closing_balance_cr = 0
            else:
                account.closing_balance_cr = (
                    account.opening_balance_cr + 
                    account.period_credits - 
                    account.period_debits
                )
                account.closing_balance_dr = 0
            
            # Create GL entry
            gl_entry = GeneralLedgerEntry(
                id=str(uuid.uuid4()),
                account_code=line.account_code,
                journal_entry_id=entry.id,
                entry_date=entry.entry_date,
                description=line.description or entry.description,
                debit_amount=line.debit_amount,
                credit_amount=line.credit_amount,
                running_balance=abs(
                    account.closing_balance_dr - account.closing_balance_cr
                ),
                posted_date=posted_date
            )
            
            gl_entries.append(gl_entry)
            general_ledger.append(gl_entry)
    
    # Update entry status
    entry.status = JournalEntryStatus.POSTED
    entry.posted_date = posted_date
    entry.posted_by = request.posted_by
    
    return PostJournalEntryResponse(
        success=True,
        message="Journal entry posted successfully",
        general_ledger_entries=gl_entries
    )

@router.get("/general-ledger", response_model=List[GeneralLedgerEntry])
async def get_general_ledger(
    account_code: Optional[str] = None,
    limit: int = 100
) -> List[GeneralLedgerEntry]:
    """Get general ledger entries"""
    entries = general_ledger
    
    if account_code:
        entries = [e for e in entries if e.account_code == account_code]
    
    # Sort by posted date descending
    entries.sort(key=lambda x: x.posted_date, reverse=True)
    
    return entries[:limit]

@router.get("/trial-balance", response_model=TrialBalanceReport)
async def get_trial_balance() -> TrialBalanceReport:
    """Get trial balance (always balanced due to double-entry)"""
    
    tb_accounts = []
    
    for account in accounts_db.values():
        tb = TrialBalance(
            account_code=account.account_code,
            account_name=account.account_name,
            account_type=account.account_type,
            opening_balance_dr=account.opening_balance_dr,
            opening_balance_cr=account.opening_balance_cr,
            period_debits=account.period_debits,
            period_credits=account.period_credits,
            closing_balance_dr=account.closing_balance_dr,
            closing_balance_cr=account.closing_balance_cr
        )
        tb_accounts.append(tb)
    
    # Calculate totals
    total_debits = sum(acc.closing_balance_dr for acc in tb_accounts)
    total_credits = sum(acc.closing_balance_cr for acc in tb_accounts)
    
    return TrialBalanceReport(
        accounts=tb_accounts,
        total_debits=total_debits,
        total_credits=total_credits,
        is_balanced=abs(total_debits - total_credits) < 0.01,
        report_date=datetime.now().isoformat()
    )

@router.post("/validate", response_model=ValidationResult)
async def validate_entry(entry: JournalEntry) -> ValidationResult:
    """Validate a journal entry without saving"""
    return validate_journal_entry(entry)

# Initialize with some default accounts
def init_accounts():
    """Initialize default accounts"""
    default_accounts = [
        Account(
            account_code="1000",
            account_name="Cash and Cash Equivalents",
            account_type="Asset",
            normal_balance="Debit",
            is_active=True
        ),
        Account(
            account_code="1100",
            account_name="Accounts Receivable",
            account_type="Asset",
            normal_balance="Debit",
            is_active=True
        ),
        Account(
            account_code="2000",
            account_name="Accounts Payable",
            account_type="Liability",
            normal_balance="Credit",
            is_active=True
        ),
        Account(
            account_code="3000",
            account_name="Share Capital",
            account_type="Equity",
            normal_balance="Credit",
            is_active=True
        ),
        Account(
            account_code="4000",
            account_name="Insurance Revenue",
            account_type="Revenue",
            normal_balance="Credit",
            is_active=True
        ),
        Account(
            account_code="5000",
            account_name="Operating Expenses",
            account_type="Expense",
            normal_balance="Debit",
            is_active=True
        )
    ]
    
    for account in default_accounts:
        accounts_db[account.account_code] = account

# Initialize on module load
init_accounts()