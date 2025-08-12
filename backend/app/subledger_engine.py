"""
IFRS17 Subledger & General Ledger System
Based on INSURE360-GH Blueprint Specifications

Features:
- Chart of Accounts for IFRS17
- Posting rules (recognition, service, finance, assumption changes, loss component, OCI policy)  
- Journal entry creation and approval workflow
- Period locks and audit trail
- GL export (CSV/API)
- Event-driven posting from IFRS17 measurements
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Union
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
import uuid
import logging
import json

logger = logging.getLogger(__name__)

class AccountType(str, Enum):
    ASSET = "Asset"
    LIABILITY = "Liability" 
    EQUITY = "Equity"
    REVENUE = "Revenue"
    EXPENSE = "Expense"

class JournalEntryType(str, Enum):
    # IFRS17 specific
    INITIAL_RECOGNITION = "initial_recognition"
    SERVICE_REVENUE = "service_revenue"
    INSURANCE_FINANCE = "insurance_finance"
    ASSUMPTION_CHANGE = "assumption_change" 
    LOSS_COMPONENT = "loss_component"
    ONEROUS_PROVISION = "onerous_provision"
    
    # Operations
    PREMIUM_COLLECTION = "premium_collection"
    CLAIMS_PAYMENT = "claims_payment"
    ACQUISITION_COST = "acquisition_cost"
    COMMISSION_PAYMENT = "commission_payment"
    
    # General
    MANUAL_JOURNAL = "manual_journal"
    ADJUSTMENT = "adjustment"
    REVERSAL = "reversal"

class OCIPolicy(str, Enum):
    """Other Comprehensive Income policy choices"""
    DISAGGREGATION = "disaggregation"  # Separate insurance finance income/expense
    NO_DISAGGREGATION = "no_disaggregation"  # All through P&L

class PostingStatus(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    POSTED = "posted"
    REJECTED = "rejected"

@dataclass
class Account:
    """Chart of accounts entry"""
    account_code: str
    account_name: str
    account_type: AccountType
    parent_account: Optional[str] = None
    is_control_account: bool = False
    ifrs17_category: Optional[str] = None  # e.g., "CSM", "LIC", "LRC", "RA"
    currency: str = "GHS"
    active: bool = True
    created_date: datetime = field(default_factory=datetime.now)

@dataclass 
class JournalLine:
    """Individual journal entry line"""
    line_id: str
    account_code: str
    description: str
    debit_amount: Decimal
    credit_amount: Decimal
    analytical_dimensions: Dict[str, str] = field(default_factory=dict)
    
    @property
    def net_amount(self) -> Decimal:
        return self.debit_amount - self.credit_amount

@dataclass
class JournalEntry:
    """Complete journal entry with header and lines"""
    je_id: str
    je_number: str
    je_date: date
    je_type: JournalEntryType
    description: str
    reference_id: Optional[str]  # Link to source transaction
    lines: List[JournalLine]
    status: PostingStatus = PostingStatus.DRAFT
    created_by: str = "system"
    created_date: datetime = field(default_factory=datetime.now)
    approved_by: Optional[str] = None
    approved_date: Optional[datetime] = None
    posted_date: Optional[datetime] = None
    oci_policy: Optional[OCIPolicy] = None
    period_year: int = field(default_factory=lambda: datetime.now().year)
    period_month: int = field(default_factory=lambda: datetime.now().month)
    
    @property
    def total_debit(self) -> Decimal:
        return sum(line.debit_amount for line in self.lines)
    
    @property
    def total_credit(self) -> Decimal:
        return sum(line.credit_amount for line in self.lines)
    
    @property
    def is_balanced(self) -> bool:
        return abs(self.total_debit - self.total_credit) < Decimal('0.01')

@dataclass
class PostingRule:
    """Rule for automatic journal entry creation"""
    rule_id: str
    name: str
    event_type: str  # What triggers this rule
    je_type: JournalEntryType
    account_mappings: Dict[str, str]  # source_field -> account_code
    conditions: Dict[str, Any] = field(default_factory=dict)
    active: bool = True

@dataclass
class PeriodLock:
    """Period lock control"""
    period_year: int
    period_month: int
    locked: bool
    locked_by: str
    locked_date: datetime
    unlock_reason: Optional[str] = None

@dataclass
class TrialBalance:
    """Trial balance entry"""
    account_code: str
    account_name: str
    account_type: AccountType
    opening_balance: Decimal
    period_debits: Decimal
    period_credits: Decimal
    closing_balance: Decimal
    
    @property
    def net_movement(self) -> Decimal:
        return self.period_debits - self.period_credits

class ChartOfAccounts:
    """IFRS17 Chart of Accounts for Ghanaian Insurers"""
    
    @staticmethod
    def get_ifrs17_chart() -> List[Account]:
        """Get comprehensive IFRS17 chart of accounts"""
        accounts = [
            # ASSETS
            Account("1000", "ASSETS", AccountType.ASSET, is_control_account=True),
            Account("1100", "Cash and Cash Equivalents", AccountType.ASSET, "1000"),
            Account("1110", "Cash at Bank - GHS", AccountType.ASSET, "1100"),
            Account("1120", "Cash at Bank - USD", AccountType.ASSET, "1100"),
            Account("1130", "Money Market Funds", AccountType.ASSET, "1100"),
            
            Account("1200", "Financial Assets", AccountType.ASSET, "1000"),
            Account("1210", "Government Securities", AccountType.ASSET, "1200"),
            Account("1220", "Corporate Bonds", AccountType.ASSET, "1200"),
            Account("1230", "Equity Securities", AccountType.ASSET, "1200"),
            
            Account("1300", "Insurance Receivables", AccountType.ASSET, "1000"),
            Account("1310", "Premiums Receivable", AccountType.ASSET, "1300"),
            Account("1320", "Reinsurance Receivables", AccountType.ASSET, "1300"),
            Account("1330", "Commission Receivables", AccountType.ASSET, "1300"),
            
            Account("1400", "Reinsurance Contract Assets", AccountType.ASSET, "1000", 
                   ifrs17_category="Reinsurance_Assets"),
            Account("1410", "Reinsurance CSM Asset", AccountType.ASSET, "1400", 
                   ifrs17_category="Reinsurance_CSM"),
            Account("1420", "Reinsurance LIC Asset", AccountType.ASSET, "1400",
                   ifrs17_category="Reinsurance_LIC"),
            
            # LIABILITIES  
            Account("2000", "LIABILITIES", AccountType.LIABILITY, is_control_account=True),
            Account("2100", "Insurance Contract Liabilities", AccountType.LIABILITY, "2000",
                   ifrs17_category="Insurance_Liabilities"),
            Account("2110", "Liability for Remaining Coverage - CSM", AccountType.LIABILITY, "2100",
                   ifrs17_category="CSM"),
            Account("2115", "Liability for Remaining Coverage - Loss Component", AccountType.LIABILITY, "2100",
                   ifrs17_category="Loss_Component"),  
            Account("2120", "Liability for Remaining Coverage - Risk Adjustment", AccountType.LIABILITY, "2100",
                   ifrs17_category="RA"),
            Account("2130", "Liability for Incurred Claims - Best Estimate", AccountType.LIABILITY, "2100",
                   ifrs17_category="LIC"),
            Account("2135", "Liability for Incurred Claims - Risk Adjustment", AccountType.LIABILITY, "2100",
                   ifrs17_category="RA"),
            
            Account("2200", "Other Financial Liabilities", AccountType.LIABILITY, "2000"),
            Account("2210", "Accounts Payable", AccountType.LIABILITY, "2200"),
            Account("2220", "Accrued Expenses", AccountType.LIABILITY, "2200"),
            Account("2230", "Reinsurance Payables", AccountType.LIABILITY, "2200"),
            
            # EQUITY
            Account("3000", "EQUITY", AccountType.EQUITY, is_control_account=True),
            Account("3100", "Share Capital", AccountType.EQUITY, "3000"),
            Account("3200", "Retained Earnings", AccountType.EQUITY, "3000"),
            Account("3300", "Other Comprehensive Income", AccountType.EQUITY, "3000"),
            Account("3310", "Insurance Finance - OCI", AccountType.EQUITY, "3300"),
            
            # REVENUE
            Account("4000", "REVENUE", AccountType.REVENUE, is_control_account=True),
            Account("4100", "Insurance Revenue", AccountType.REVENUE, "4000",
                   ifrs17_category="Insurance_Revenue"),
            Account("4110", "Insurance Revenue - CSM Release", AccountType.REVENUE, "4100"),
            Account("4120", "Insurance Revenue - Risk Adjustment Release", AccountType.REVENUE, "4100"),
            Account("4130", "Insurance Revenue - Experience Adjustments", AccountType.REVENUE, "4100"),
            
            Account("4200", "Reinsurance Revenue", AccountType.REVENUE, "4000"),
            Account("4210", "Ceding Commission Income", AccountType.REVENUE, "4200"),
            
            Account("4300", "Investment Income", AccountType.REVENUE, "4000"),
            Account("4310", "Interest Income", AccountType.REVENUE, "4300"),
            Account("4320", "Dividend Income", AccountType.REVENUE, "4300"),
            Account("4330", "Realized Gains", AccountType.REVENUE, "4300"),
            
            # EXPENSES
            Account("5000", "EXPENSES", AccountType.EXPENSE, is_control_account=True),
            Account("5100", "Insurance Service Expenses", AccountType.EXPENSE, "5000"),
            Account("5110", "Claims and Benefits Incurred", AccountType.EXPENSE, "5100"),
            Account("5120", "Claims Handling Costs", AccountType.EXPENSE, "5100"),
            Account("5130", "Experience Adjustments - Unfavorable", AccountType.EXPENSE, "5100"),
            Account("5140", "Losses on Onerous Contracts", AccountType.EXPENSE, "5100"),
            
            Account("5200", "Insurance Acquisition Expenses", AccountType.EXPENSE, "5000"),
            Account("5210", "Commission Expenses", AccountType.EXPENSE, "5200"),
            Account("5220", "Underwriting Expenses", AccountType.EXPENSE, "5200"),
            Account("5230", "Policy Administration Expenses", AccountType.EXPENSE, "5200"),
            
            Account("5300", "Finance Costs", AccountType.EXPENSE, "5000"),
            Account("5310", "Insurance Finance Costs", AccountType.EXPENSE, "5300",
                   ifrs17_category="Insurance_Finance"),
            Account("5320", "Investment Management Costs", AccountType.EXPENSE, "5300"),
            
            Account("5400", "Operating Expenses", AccountType.EXPENSE, "5000"),
            Account("5410", "Staff Costs", AccountType.EXPENSE, "5400"),
            Account("5420", "Technology Costs", AccountType.EXPENSE, "5400"),
            Account("5430", "Regulatory Costs", AccountType.EXPENSE, "5400"),
        ]
        
        return accounts

class SubledgerEngine:
    """Main subledger and GL posting engine"""
    
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
        self.journal_entries: Dict[str, JournalEntry] = {}
        self.posting_rules: Dict[str, PostingRule] = {}
        self.period_locks: Dict[str, PeriodLock] = {}
        self.logger = logger
        
        # Initialize with IFRS17 chart of accounts
        self._setup_chart_of_accounts()
        self._setup_posting_rules()
    
    def _setup_chart_of_accounts(self):
        """Initialize chart of accounts"""
        for account in ChartOfAccounts.get_ifrs17_chart():
            self.accounts[account.account_code] = account
            
    def _setup_posting_rules(self):
        """Setup standard IFRS17 posting rules"""
        
        # Initial recognition of insurance contracts
        self.posting_rules["initial_recognition"] = PostingRule(
            rule_id="initial_recognition",
            name="Initial Recognition of Insurance Contracts",
            event_type="contract_group_recognized",
            je_type=JournalEntryType.INITIAL_RECOGNITION,
            account_mappings={
                "premium_amount": "1310",  # Premiums Receivable
                "csm_amount": "2110",      # CSM Liability
                "risk_adjustment": "2120", # RA Liability
                "loss_component": "2115"   # Loss Component
            }
        )
        
        # Service revenue release
        self.posting_rules["service_revenue"] = PostingRule(
            rule_id="service_revenue", 
            name="Release of Service Revenue",
            event_type="csm_released",
            je_type=JournalEntryType.SERVICE_REVENUE,
            account_mappings={
                "csm_release": "2110",     # CSM Liability (Dr)
                "revenue_amount": "4110"   # Insurance Revenue (Cr)
            }
        )
        
        # Claims incurred
        self.posting_rules["claims_incurred"] = PostingRule(
            rule_id="claims_incurred",
            name="Claims Incurred", 
            event_type="claim_recognized",
            je_type=JournalEntryType.CLAIMS_PAYMENT,
            account_mappings={
                "claims_amount": "5110",   # Claims Expense (Dr)
                "claims_liability": "2130" # Claims Liability (Cr)
            }
        )
        
        # Premium collection
        self.posting_rules["premium_collection"] = PostingRule(
            rule_id="premium_collection",
            name="Premium Collection",
            event_type="premium_collected", 
            je_type=JournalEntryType.PREMIUM_COLLECTION,
            account_mappings={
                "cash_amount": "1110",     # Cash (Dr)
                "premium_receivable": "1310" # Premium Receivable (Cr)
            }
        )
        
    def create_journal_entry(self, je_type: JournalEntryType, reference_id: str,
                           entries: List[Dict[str, Any]], description: str,
                           je_date: date = None, oci_policy: OCIPolicy = None) -> JournalEntry:
        """Create a journal entry from posting data"""
        
        if je_date is None:
            je_date = date.today()
            
        je_id = str(uuid.uuid4())
        je_number = self._generate_je_number(je_type, je_date)
        
        lines = []
        for entry in entries:
            line_id = str(uuid.uuid4())
            lines.append(JournalLine(
                line_id=line_id,
                account_code=entry["account_code"],
                description=entry.get("description", description),
                debit_amount=Decimal(str(entry.get("debit", 0))),
                credit_amount=Decimal(str(entry.get("credit", 0))),
                analytical_dimensions=entry.get("dimensions", {})
            ))
        
        journal_entry = JournalEntry(
            je_id=je_id,
            je_number=je_number, 
            je_date=je_date,
            je_type=je_type,
            description=description,
            reference_id=reference_id,
            lines=lines,
            oci_policy=oci_policy,
            period_year=je_date.year,
            period_month=je_date.month
        )
        
        # Validate journal entry
        if not journal_entry.is_balanced:
            raise ValueError(f"Journal entry {je_number} is not balanced. "
                           f"Dr: {journal_entry.total_debit}, Cr: {journal_entry.total_credit}")
        
        self.journal_entries[je_id] = journal_entry
        self.logger.info(f"Created journal entry {je_number} for {reference_id}")
        
        return journal_entry
    
    def _generate_je_number(self, je_type: JournalEntryType, je_date: date) -> str:
        """Generate sequential journal entry number"""
        prefix_map = {
            JournalEntryType.INITIAL_RECOGNITION: "IR",
            JournalEntryType.SERVICE_REVENUE: "SR", 
            JournalEntryType.INSURANCE_FINANCE: "IF",
            JournalEntryType.ASSUMPTION_CHANGE: "AC",
            JournalEntryType.LOSS_COMPONENT: "LC",
            JournalEntryType.PREMIUM_COLLECTION: "PC",
            JournalEntryType.CLAIMS_PAYMENT: "CP",
            JournalEntryType.MANUAL_JOURNAL: "MJ"
        }
        
        prefix = prefix_map.get(je_type, "GJ")
        date_str = je_date.strftime("%Y%m")
        
        # Count existing entries of same type for sequence
        existing_count = len([je for je in self.journal_entries.values() 
                            if je.je_type == je_type and 
                            je.je_date.year == je_date.year and
                            je.je_date.month == je_date.month])
        
        sequence = existing_count + 1
        
        return f"{prefix}{date_str}{sequence:04d}"
    
    def post_ifrs17_initial_recognition(self, group_measurement) -> JournalEntry:
        """Post initial recognition of IFRS17 contract group"""
        
        entries = []
        
        # Premium receivable (if not collected)
        if hasattr(group_measurement, 'premium_receivable') and group_measurement.premium_receivable > 0:
            entries.append({
                "account_code": "1310",
                "description": f"Premium receivable - Group {group_measurement.group_id}",
                "debit": float(group_measurement.premium_receivable),
                "dimensions": {"group_id": group_measurement.group_id}
            })
        
        # CSM liability
        if group_measurement.csm and group_measurement.csm.opening_csm > 0:
            entries.append({
                "account_code": "2110", 
                "description": f"CSM liability - Group {group_measurement.group_id}",
                "credit": float(group_measurement.csm.opening_csm),
                "dimensions": {"group_id": group_measurement.group_id}
            })
        
        # Risk adjustment liability
        if group_measurement.fulfilment_cashflows.risk_adjustment > 0:
            entries.append({
                "account_code": "2120",
                "description": f"Risk adjustment - Group {group_measurement.group_id}", 
                "credit": float(group_measurement.fulfilment_cashflows.risk_adjustment),
                "dimensions": {"group_id": group_measurement.group_id}
            })
        
        # Loss component (onerous contracts)
        if group_measurement.loss_component > 0:
            entries.append({
                "account_code": "5140",  # Loss on onerous contracts (expense)
                "description": f"Onerous contract loss - Group {group_measurement.group_id}",
                "debit": float(group_measurement.loss_component),
                "dimensions": {"group_id": group_measurement.group_id}
            })
            
            entries.append({
                "account_code": "2115",  # Loss component liability
                "description": f"Loss component liability - Group {group_measurement.group_id}",
                "credit": float(group_measurement.loss_component),
                "dimensions": {"group_id": group_measurement.group_id}
            })
        
        return self.create_journal_entry(
            je_type=JournalEntryType.INITIAL_RECOGNITION,
            reference_id=group_measurement.group_id,
            entries=entries,
            description=f"Initial recognition - Contract group {group_measurement.group_id}",
            je_date=group_measurement.measurement_date
        )
    
    def post_service_revenue_release(self, csm_movement, group_id: str, 
                                   release_date: date) -> JournalEntry:
        """Post service revenue release from CSM"""
        
        entries = [
            {
                "account_code": "2110",  # CSM liability
                "description": f"CSM release - Group {group_id}",
                "debit": float(csm_movement.services_released),
                "dimensions": {"group_id": group_id}
            },
            {
                "account_code": "4110",  # Insurance revenue
                "description": f"Insurance service revenue - Group {group_id}",
                "credit": float(csm_movement.services_released),
                "dimensions": {"group_id": group_id}
            }
        ]
        
        return self.create_journal_entry(
            je_type=JournalEntryType.SERVICE_REVENUE,
            reference_id=group_id,
            entries=entries,
            description=f"Service revenue release - Group {group_id}",
            je_date=release_date
        )
    
    def post_insurance_finance(self, finance_amount: Decimal, group_id: str,
                             finance_date: date, oci_policy: OCIPolicy) -> JournalEntry:
        """Post insurance finance income/expense"""
        
        if oci_policy == OCIPolicy.DISAGGREGATION:
            # Split between P&L and OCI
            pl_portion = finance_amount * Decimal('0.7')  # Simplified allocation
            oci_portion = finance_amount * Decimal('0.3')
            
            entries = [
                {
                    "account_code": "2110",  # CSM/Insurance liability
                    "description": f"Insurance finance adjustment - Group {group_id}",
                    "debit": float(finance_amount) if finance_amount > 0 else 0,
                    "credit": float(-finance_amount) if finance_amount < 0 else 0,
                    "dimensions": {"group_id": group_id}
                },
                {
                    "account_code": "5310",  # Insurance finance P&L
                    "description": f"Insurance finance P&L - Group {group_id}",
                    "debit": float(-pl_portion) if pl_portion < 0 else 0,
                    "credit": float(pl_portion) if pl_portion > 0 else 0,
                    "dimensions": {"group_id": group_id}
                },
                {
                    "account_code": "3310",  # Insurance finance OCI
                    "description": f"Insurance finance OCI - Group {group_id}",
                    "debit": float(-oci_portion) if oci_portion < 0 else 0,
                    "credit": float(oci_portion) if oci_portion > 0 else 0,
                    "dimensions": {"group_id": group_id}
                }
            ]
        else:
            # All through P&L
            entries = [
                {
                    "account_code": "2110",
                    "description": f"Insurance finance adjustment - Group {group_id}",
                    "debit": float(finance_amount) if finance_amount > 0 else 0,
                    "credit": float(-finance_amount) if finance_amount < 0 else 0,
                    "dimensions": {"group_id": group_id}
                },
                {
                    "account_code": "5310",
                    "description": f"Insurance finance expense - Group {group_id}",  
                    "debit": float(-finance_amount) if finance_amount < 0 else 0,
                    "credit": float(finance_amount) if finance_amount > 0 else 0,
                    "dimensions": {"group_id": group_id}
                }
            ]
        
        return self.create_journal_entry(
            je_type=JournalEntryType.INSURANCE_FINANCE,
            reference_id=group_id,
            entries=entries,
            description=f"Insurance finance - Group {group_id}",
            je_date=finance_date,
            oci_policy=oci_policy
        )
    
    def approve_journal_entry(self, je_id: str, approved_by: str) -> bool:
        """Approve journal entry for posting"""
        
        if je_id not in self.journal_entries:
            return False
        
        je = self.journal_entries[je_id]
        
        # Check period lock
        if self._is_period_locked(je.period_year, je.period_month):
            raise ValueError(f"Period {je.period_year}-{je.period_month:02d} is locked")
        
        je.status = PostingStatus.APPROVED
        je.approved_by = approved_by
        je.approved_date = datetime.now()
        
        self.logger.info(f"Journal entry {je.je_number} approved by {approved_by}")
        return True
    
    def post_journal_entry(self, je_id: str) -> bool:
        """Post approved journal entry to GL"""
        
        if je_id not in self.journal_entries:
            return False
        
        je = self.journal_entries[je_id]
        
        if je.status != PostingStatus.APPROVED:
            raise ValueError(f"Journal entry {je.je_number} not approved for posting")
        
        # Validate all accounts exist
        for line in je.lines:
            if line.account_code not in self.accounts:
                raise ValueError(f"Account {line.account_code} not found in chart of accounts")
        
        je.status = PostingStatus.POSTED
        je.posted_date = datetime.now()
        
        self.logger.info(f"Journal entry {je.je_number} posted to GL")
        return True
    
    def lock_period(self, year: int, month: int, locked_by: str):
        """Lock accounting period"""
        
        period_key = f"{year}_{month:02d}"
        self.period_locks[period_key] = PeriodLock(
            period_year=year,
            period_month=month,
            locked=True,
            locked_by=locked_by,
            locked_date=datetime.now()
        )
        
        self.logger.info(f"Period {year}-{month:02d} locked by {locked_by}")
    
    def _is_period_locked(self, year: int, month: int) -> bool:
        """Check if period is locked"""
        period_key = f"{year}_{month:02d}"
        return period_key in self.period_locks and self.period_locks[period_key].locked
    
    def generate_trial_balance(self, as_of_date: date) -> List[TrialBalance]:
        """Generate trial balance as of date"""
        
        balances = {}
        
        # Initialize all accounts
        for account_code, account in self.accounts.items():
            balances[account_code] = {
                "account": account,
                "opening": Decimal('0'),
                "debits": Decimal('0'), 
                "credits": Decimal('0')
            }
        
        # Sum posted journal entries up to as_of_date
        for je in self.journal_entries.values():
            if je.status == PostingStatus.POSTED and je.je_date <= as_of_date:
                for line in je.lines:
                    if line.account_code in balances:
                        balances[line.account_code]["debits"] += line.debit_amount
                        balances[line.account_code]["credits"] += line.credit_amount
        
        # Calculate closing balances
        trial_balance = []
        for account_code, data in balances.items():
            account = data["account"]
            opening = data["opening"]
            debits = data["debits"]
            credits = data["credits"]
            
            # Calculate closing balance based on account type
            if account.account_type in [AccountType.ASSET, AccountType.EXPENSE]:
                closing = opening + debits - credits
            else:  # LIABILITY, EQUITY, REVENUE
                closing = opening + credits - debits
            
            if opening != 0 or debits != 0 or credits != 0 or closing != 0:
                trial_balance.append(TrialBalance(
                    account_code=account_code,
                    account_name=account.account_name,
                    account_type=account.account_type,
                    opening_balance=opening,
                    period_debits=debits,
                    period_credits=credits,
                    closing_balance=closing
                ))
        
        return sorted(trial_balance, key=lambda x: x.account_code)
    
    def export_journal_entries_csv(self, from_date: date, to_date: date) -> str:
        """Export journal entries to CSV format"""
        
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            "JE_Number", "JE_Date", "JE_Type", "Status", "Description", 
            "Account_Code", "Account_Name", "Debit", "Credit", "Reference_ID"
        ])
        
        # Data rows
        for je in self.journal_entries.values():
            if from_date <= je.je_date <= to_date:
                for line in je.lines:
                    account_name = self.accounts.get(line.account_code, Account("", "", AccountType.ASSET)).account_name
                    writer.writerow([
                        je.je_number,
                        je.je_date.isoformat(),
                        je.je_type.value,
                        je.status.value,
                        je.description,
                        line.account_code,
                        account_name,
                        str(line.debit_amount),
                        str(line.credit_amount),
                        je.reference_id or ""
                    ])
        
        return output.getvalue()

# Event-driven posting integration
class EventProcessor:
    """Process IFRS17 measurement events into journal entries"""
    
    def __init__(self, subledger: SubledgerEngine):
        self.subledger = subledger
    
    def process_initial_recognition(self, contract_group_measurement):
        """Process initial recognition event"""
        return self.subledger.post_ifrs17_initial_recognition(contract_group_measurement)
    
    def process_csm_release(self, csm_movement, group_id: str, release_date: date):
        """Process CSM release event"""
        return self.subledger.post_service_revenue_release(csm_movement, group_id, release_date)
    
    def process_finance_movement(self, finance_amount: Decimal, group_id: str, 
                                finance_date: date, oci_policy: OCIPolicy = OCIPolicy.NO_DISAGGREGATION):
        """Process insurance finance movement"""
        return self.subledger.post_insurance_finance(finance_amount, group_id, finance_date, oci_policy)