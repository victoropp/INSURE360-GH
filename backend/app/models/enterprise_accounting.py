"""
Enterprise Accounting Models for INSURE360-GH
World-class implementation following Ghana Insurance blueprint
IFRS17 compliant, NIC Ghana approved
"""
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field, validator
from enum import Enum
import uuid

# ==================== ENUMS ====================

class AccountType(str, Enum):
    ASSET = "Asset"
    LIABILITY = "Liability"
    EQUITY = "Equity"
    REVENUE = "Revenue"
    EXPENSE = "Expense"

class NormalBalance(str, Enum):
    DEBIT = "Debit"
    CREDIT = "Credit"

class TransactionStatus(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    POSTED = "posted"
    CANCELLED = "cancelled"
    REVERSED = "reversed"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"
    OVERDUE = "overdue"
    WRITTEN_OFF = "written_off"
    CANCELLED = "cancelled"

class PaymentMethod(str, Enum):
    CASH = "cash"
    BANK_TRANSFER = "bank_transfer"
    CHEQUE = "cheque"
    MOBILE_MONEY = "mobile_money"
    CARD = "card"
    ELECTRONIC = "electronic"

class IFRS17Category(str, Enum):
    INSURANCE_REVENUE = "Insurance_Revenue"
    INSURANCE_EXPENSE = "Insurance_Expense"
    INSURANCE_ASSET = "Insurance_Asset"
    INSURANCE_LIABILITY = "Insurance_Liability"
    REINSURANCE_ASSET = "Reinsurance_Asset"
    REINSURANCE_LIABILITY = "Reinsurance_Liability"
    CSM = "CSM"
    RISK_ADJUSTMENT = "Risk_Adjustment"
    LOSS_COMPONENT = "Loss_Component"
    OCI_INSURANCE = "OCI_Insurance"
    INVESTMENT_INCOME = "Investment_Income"

class NICReportingLine(str, Enum):
    # NIC Ghana statutory reporting lines
    PREMIUM_INCOME = "premium_income"
    CLAIMS_PAID = "claims_paid"
    OUTSTANDING_CLAIMS = "outstanding_claims"
    UNEARNED_PREMIUMS = "unearned_premiums"
    REINSURANCE_RECOVERIES = "reinsurance_recoveries"
    COMMISSION_EXPENSES = "commission_expenses"
    MANAGEMENT_EXPENSES = "management_expenses"
    INVESTMENT_INCOME = "investment_income"
    SOLVENCY_CAPITAL = "solvency_capital"

# ==================== GENERAL LEDGER ====================

class ChartOfAccount(BaseModel):
    """Enterprise Chart of Accounts - Ghana Insurance compliant"""
    account_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    account_code: str = Field(..., description="Unique account code")
    account_name: str = Field(..., description="Account description")
    account_type: AccountType
    parent_account_code: Optional[str] = None
    normal_balance: NormalBalance
    is_active: bool = True
    is_control_account: bool = False
    requires_analysis: bool = False
    
    # IFRS17 specific
    ifrs17_category: Optional[IFRS17Category] = None
    contract_group_id: Optional[str] = None
    
    # NIC Ghana specific
    nic_reporting_line: Optional[NICReportingLine] = None
    solvency_classification: Optional[str] = None
    
    # Balances (always maintained in GHS)
    opening_balance_dr: Decimal = Field(default=Decimal('0'), decimal_places=2)
    opening_balance_cr: Decimal = Field(default=Decimal('0'), decimal_places=2)
    period_debits: Decimal = Field(default=Decimal('0'), decimal_places=2)
    period_credits: Decimal = Field(default=Decimal('0'), decimal_places=2)
    closing_balance_dr: Decimal = Field(default=Decimal('0'), decimal_places=2)
    closing_balance_cr: Decimal = Field(default=Decimal('0'), decimal_places=2)
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    modified_date: datetime = Field(default_factory=datetime.utcnow)
    modified_by: Optional[str] = None
    is_reconciled: bool = False
    last_reconciled_date: Optional[datetime] = None

class GeneralLedgerEntry(BaseModel):
    """General Ledger transaction entry"""
    gl_entry_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    journal_entry_id: str = Field(..., description="Parent journal entry")
    account_code: str
    
    # Transaction details
    transaction_date: date
    posting_date: datetime = Field(default_factory=datetime.utcnow)
    description: str
    reference: Optional[str] = None
    
    # Amounts (always in GHS)
    debit_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    credit_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    
    # Running balance after this transaction
    running_balance: Decimal = Field(decimal_places=2)
    
    # Source tracking
    source_system: str = Field(default="INSURE360-GH")
    source_transaction_id: Optional[str] = None
    contract_group_id: Optional[str] = None  # IFRS17 traceability
    policy_id: Optional[str] = None
    
    # Status
    status: TransactionStatus = TransactionStatus.POSTED
    posted_by: str
    approved_by: Optional[str] = None
    approval_date: Optional[datetime] = None
    
    # Reversal tracking
    reversal_entry_id: Optional[str] = None
    is_reversed: bool = False
    reversal_reason: Optional[str] = None

class JournalEntryHeader(BaseModel):
    """Enhanced Journal Entry Header for enterprise use"""
    je_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    je_number: str = Field(..., description="Sequential journal entry number")
    
    # Transaction details
    transaction_date: date
    posting_period: str = Field(..., description="YYYY-MM format")
    description: str
    reference: Optional[str] = None
    
    # Source and workflow
    source_system: str = Field(default="INSURE360-GH")
    source_transaction_id: Optional[str] = None
    workflow_status: TransactionStatus = TransactionStatus.DRAFT
    
    # IFRS17 specific
    ifrs17_event_type: Optional[str] = None
    contract_group_id: Optional[str] = None
    oci_policy: str = Field(default="P&L", description="P&L or OCI treatment")
    
    # Totals
    total_debits: Decimal = Field(decimal_places=2)
    total_credits: Decimal = Field(decimal_places=2)
    is_balanced: bool = True
    
    # Audit trail
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    posted_date: Optional[datetime] = None
    posted_by: Optional[str] = None
    approved_date: Optional[datetime] = None
    approved_by: Optional[str] = None
    
    # Period lock compliance
    period_locked: bool = False
    lock_override_reason: Optional[str] = None
    lock_override_by: Optional[str] = None

class JournalEntryLine(BaseModel):
    """Journal Entry Line Item"""
    line_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    je_id: str
    line_number: int
    
    # Account details
    account_code: str
    analysis_code: Optional[str] = None  # For subsidiary ledger analysis
    
    # Amounts
    debit_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    credit_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    
    # Description
    description: Optional[str] = None
    
    # Source tracking
    source_document_type: Optional[str] = None
    source_document_id: Optional[str] = None
    
    @validator('credit_amount')
    def validate_amounts(cls, v, values):
        debit = values.get('debit_amount', Decimal('0'))
        if debit > 0 and v > 0:
            raise ValueError("Cannot have both debit and credit amounts")
        if debit == 0 and v == 0:
            raise ValueError("Must have either debit or credit amount")
        return v

# ==================== ACCOUNTS PAYABLE ====================

class Supplier(BaseModel):
    """Supplier/Vendor master data"""
    supplier_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    supplier_code: str = Field(..., description="Unique supplier code")
    supplier_name: str
    supplier_type: str = Field(default="Vendor")  # Vendor, Reinsurer, Service Provider, etc.
    
    # Contact information
    contact_person: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: str = Field(default="Ghana")
    
    # Financial details
    currency: str = Field(default="GHS")
    payment_terms: str = Field(default="30 days")
    credit_limit: Optional[Decimal] = None
    
    # Tax and regulatory
    tin_number: Optional[str] = None
    vat_registration: Optional[str] = None
    withholding_tax_rate: Decimal = Field(default=Decimal('0'), decimal_places=4)
    
    # Banking
    bank_name: Optional[str] = None
    bank_account_number: Optional[str] = None
    bank_branch: Optional[str] = None
    mobile_money_number: Optional[str] = None
    
    # Status
    is_active: bool = True
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    
    # Reinsurance specific
    is_reinsurer: bool = False
    reinsurer_rating: Optional[str] = None
    treaty_types: List[str] = Field(default_factory=list)

class AccountsPayableInvoice(BaseModel):
    """Accounts Payable Invoice"""
    ap_invoice_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    invoice_number: str
    supplier_id: str
    
    # Invoice details
    invoice_date: date
    due_date: date
    payment_terms: str
    
    # Amounts (all in supplier currency, with GHS equivalent)
    currency: str
    exchange_rate: Decimal = Field(default=Decimal('1'), decimal_places=6)
    
    gross_amount: Decimal = Field(decimal_places=2)
    discount_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    tax_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    withholding_tax: Decimal = Field(default=Decimal('0'), decimal_places=2)
    net_amount: Decimal = Field(decimal_places=2)
    
    # GHS equivalents
    gross_amount_ghs: Decimal = Field(decimal_places=2)
    net_amount_ghs: Decimal = Field(decimal_places=2)
    
    # Payment tracking
    amount_paid: Decimal = Field(default=Decimal('0'), decimal_places=2)
    amount_outstanding: Decimal = Field(decimal_places=2)
    payment_status: PaymentStatus = PaymentStatus.PENDING
    
    # Categorization
    expense_category: str
    gl_account_code: str
    cost_center: Optional[str] = None
    project_code: Optional[str] = None
    
    # IFRS17 tracking
    contract_group_id: Optional[str] = None
    ifrs17_category: Optional[IFRS17Category] = None
    
    # Approval workflow
    status: TransactionStatus = TransactionStatus.DRAFT
    approved_by: Optional[str] = None
    approval_date: Optional[datetime] = None
    
    # Audit
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    je_id: Optional[str] = None  # Link to posted journal entry

class AccountsPayablePayment(BaseModel):
    """AP Payment record"""
    payment_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    supplier_id: str
    
    # Payment details
    payment_date: date
    payment_method: PaymentMethod
    payment_reference: str
    
    # Amounts
    currency: str
    payment_amount: Decimal = Field(decimal_places=2)
    payment_amount_ghs: Decimal = Field(decimal_places=2)
    exchange_rate: Decimal = Field(default=Decimal('1'), decimal_places=6)
    
    # Bank details
    bank_account: Optional[str] = None
    cheque_number: Optional[str] = None
    mobile_money_reference: Optional[str] = None
    
    # Applied to invoices
    invoice_applications: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Status
    status: TransactionStatus = TransactionStatus.POSTED
    posted_by: str
    je_id: Optional[str] = None

# ==================== ACCOUNTS RECEIVABLE ====================

class Customer(BaseModel):
    """Customer master data"""
    customer_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    customer_code: str
    customer_name: str
    customer_type: str = Field(default="Individual")  # Individual, Corporate, Government
    
    # Contact details
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    region: Optional[str] = None
    
    # Financial details
    credit_limit: Optional[Decimal] = None
    payment_terms: str = Field(default="30 days")
    risk_category: str = Field(default="Standard")  # Standard, High Risk, VIP
    
    # Tax details
    tin_number: Optional[str] = None
    vat_registration: Optional[str] = None
    
    # Insurance specific
    is_policyholder: bool = True
    is_broker: bool = False
    is_agent: bool = False
    license_number: Optional[str] = None  # For brokers/agents
    
    # Status
    is_active: bool = True
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str

class AccountsReceivableInvoice(BaseModel):
    """Accounts Receivable Invoice"""
    ar_invoice_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    invoice_number: str
    customer_id: str
    
    # Invoice details
    invoice_date: date
    due_date: date
    payment_terms: str
    
    # Amounts
    currency: str = Field(default="GHS")
    gross_amount: Decimal = Field(decimal_places=2)
    discount_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    tax_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    net_amount: Decimal = Field(decimal_places=2)
    
    # Collections
    amount_collected: Decimal = Field(default=Decimal('0'), decimal_places=2)
    amount_outstanding: Decimal = Field(decimal_places=2)
    payment_status: PaymentStatus = PaymentStatus.PENDING
    
    # Insurance specific
    policy_id: Optional[str] = None
    premium_type: Optional[str] = None  # New Business, Renewal, Additional
    commission_rate: Optional[Decimal] = None
    
    # Categorization
    revenue_category: str
    gl_account_code: str
    
    # IFRS17 tracking
    contract_group_id: Optional[str] = None
    ifrs17_category: Optional[IFRS17Category] = None
    
    # Status
    status: TransactionStatus = TransactionStatus.POSTED
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    je_id: Optional[str] = None

class AccountsReceivableReceipt(BaseModel):
    """AR Receipt record"""
    receipt_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    receipt_number: str
    customer_id: str
    
    # Receipt details
    receipt_date: date
    payment_method: PaymentMethod
    payment_reference: str
    
    # Amounts
    currency: str = Field(default="GHS")
    receipt_amount: Decimal = Field(decimal_places=2)
    
    # Bank/Cash details
    bank_account: Optional[str] = None
    mobile_money_reference: Optional[str] = None
    
    # Applied to invoices
    invoice_applications: List[Dict[str, Any]] = Field(default_factory=list)
    unapplied_amount: Decimal = Field(default=Decimal('0'), decimal_places=2)
    
    # Status
    status: TransactionStatus = TransactionStatus.POSTED
    posted_by: str
    je_id: Optional[str] = None
    created_date: datetime = Field(default_factory=datetime.utcnow)

# ==================== INTEGRATION MODELS ====================

class TrialBalanceReport(BaseModel):
    """Enterprise Trial Balance Report"""
    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    report_date: date
    period_start: date
    period_end: date
    
    # Accounts summary
    accounts: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Control totals
    total_debits: Decimal = Field(decimal_places=2)
    total_credits: Decimal = Field(decimal_places=2)
    is_balanced: bool = True
    variance: Decimal = Field(default=Decimal('0'), decimal_places=2)
    
    # Metadata
    generated_date: datetime = Field(default_factory=datetime.utcnow)
    generated_by: str
    version: int = 1

class PeriodLock(BaseModel):
    """Period lock control"""
    lock_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    period: str  # YYYY-MM
    lock_type: str = Field(default="HARD")  # SOFT, HARD
    locked_date: datetime = Field(default_factory=datetime.utcnow)
    locked_by: str
    unlock_date: Optional[datetime] = None
    unlock_reason: Optional[str] = None
    is_active: bool = True

class AuditTrail(BaseModel):
    """Comprehensive audit trail"""
    audit_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    table_name: str
    record_id: str
    operation: str  # INSERT, UPDATE, DELETE
    field_changes: Dict[str, Any] = Field(default_factory=dict)
    old_values: Dict[str, Any] = Field(default_factory=dict)
    new_values: Dict[str, Any] = Field(default_factory=dict)
    change_date: datetime = Field(default_factory=datetime.utcnow)
    changed_by: str
    session_id: Optional[str] = None
    ip_address: Optional[str] = None