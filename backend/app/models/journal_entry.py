"""
Journal Entry Models for Double-Entry Bookkeeping System
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field, validator
from enum import Enum

class JournalEntryStatus(str, Enum):
    DRAFT = "draft"
    POSTED = "posted"
    CANCELLED = "cancelled"

class JournalEntryLine(BaseModel):
    """Individual line item in a journal entry"""
    id: Optional[str] = None
    account_code: str
    account_name: Optional[str] = None
    description: Optional[str] = None
    debit_amount: float = Field(default=0, ge=0)
    credit_amount: float = Field(default=0, ge=0)
    
    @validator('debit_amount', 'credit_amount')
    def validate_amounts(cls, v):
        """Ensure amounts are non-negative"""
        if v < 0:
            raise ValueError("Amounts cannot be negative")
        return round(v, 2)
    
    @validator('credit_amount')
    def validate_not_both(cls, v, values):
        """Ensure not both debit and credit on same line"""
        if v > 0 and values.get('debit_amount', 0) > 0:
            raise ValueError("Cannot have both debit and credit on same line")
        return v

class JournalEntry(BaseModel):
    """Journal Entry for recording transactions"""
    id: Optional[str] = None
    entry_number: Optional[str] = None
    entry_date: str
    description: str
    reference: Optional[str] = None
    lines: List[JournalEntryLine]
    status: JournalEntryStatus = JournalEntryStatus.DRAFT
    posted_date: Optional[str] = None
    posted_by: Optional[str] = None
    created_date: Optional[str] = None
    created_by: str
    total_debits: Optional[float] = 0
    total_credits: Optional[float] = 0
    is_balanced: Optional[bool] = False
    
    @validator('lines')
    def validate_lines(cls, v):
        """Ensure at least 2 lines in journal entry"""
        if len(v) < 2:
            raise ValueError("Journal entry must have at least 2 lines")
        return v
    
    @validator('is_balanced', always=True)
    def calculate_balance(cls, v, values):
        """Calculate if entry is balanced"""
        lines = values.get('lines', [])
        total_debits = sum(line.debit_amount for line in lines)
        total_credits = sum(line.credit_amount for line in lines)
        
        # Store totals
        values['total_debits'] = round(total_debits, 2)
        values['total_credits'] = round(total_credits, 2)
        
        # Check if balanced (within penny tolerance)
        return abs(total_debits - total_credits) < 0.01
    
    def can_post(self) -> tuple[bool, str]:
        """Check if entry can be posted"""
        if self.status != JournalEntryStatus.DRAFT:
            return False, "Entry is not in draft status"
        
        if not self.is_balanced:
            return False, f"Entry is not balanced. Debits: {self.total_debits}, Credits: {self.total_credits}"
        
        if self.total_debits == 0:
            return False, "Entry has no amounts"
        
        return True, "Entry can be posted"

class GeneralLedgerEntry(BaseModel):
    """General Ledger entry created from posted journal entries"""
    id: Optional[str] = None
    account_code: str
    journal_entry_id: str
    entry_date: str
    description: str
    debit_amount: float = Field(default=0, ge=0)
    credit_amount: float = Field(default=0, ge=0)
    running_balance: float = 0
    posted_date: str

class TrialBalance(BaseModel):
    """Trial Balance summary"""
    account_code: str
    account_name: str
    account_type: str
    opening_balance_dr: float = 0
    opening_balance_cr: float = 0
    period_debits: float = 0
    period_credits: float = 0
    closing_balance_dr: float = 0
    closing_balance_cr: float = 0
    
    @property
    def is_debit_balance(self) -> bool:
        """Check if account has debit balance"""
        return self.closing_balance_dr > self.closing_balance_cr

class TrialBalanceReport(BaseModel):
    """Complete Trial Balance Report"""
    accounts: List[TrialBalance]
    total_debits: float = 0
    total_credits: float = 0
    is_balanced: bool = False
    report_date: str
    
    @validator('is_balanced', always=True)
    def calculate_balance(cls, v, values):
        """Calculate if trial balance is balanced"""
        accounts = values.get('accounts', [])
        total_debits = sum(acc.closing_balance_dr for acc in accounts)
        total_credits = sum(acc.closing_balance_cr for acc in accounts)
        
        values['total_debits'] = round(total_debits, 2)
        values['total_credits'] = round(total_credits, 2)
        
        return abs(total_debits - total_credits) < 0.01

class PostJournalEntryRequest(BaseModel):
    """Request to post a journal entry"""
    entry_id: str
    posted_by: str

class PostJournalEntryResponse(BaseModel):
    """Response from posting a journal entry"""
    success: bool
    message: str
    general_ledger_entries: Optional[List[GeneralLedgerEntry]] = None

class ValidationResult(BaseModel):
    """Result of validation check"""
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []