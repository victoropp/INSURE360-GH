from sqlalchemy import Column, String, Enum, Numeric, Date, ForeignKey, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class JournalType(str, enum.Enum):
    PREMIUM_RECOGNITION = "premium_recognition"
    CLAIM_INCURRED = "claim_incurred"
    CLAIM_PAYMENT = "claim_payment"
    EXPENSE_RECOGNITION = "expense_recognition"
    CSM_RELEASE = "csm_release"
    RISK_ADJUSTMENT = "risk_adjustment"
    LOSS_COMPONENT = "loss_component"
    EXPERIENCE_ADJUSTMENT = "experience_adjustment"
    ASSUMPTION_CHANGE = "assumption_change"
    FINANCE_INCOME = "finance_income"
    FINANCE_EXPENSE = "finance_expense"
    OCI_MOVEMENT = "oci_movement"
    REINSURANCE = "reinsurance"
    TRANSITION = "transition"

class PostingStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    POSTED = "posted"
    REVERSED = "reversed"

class JournalEntry(BaseModel):
    __tablename__ = "journal_entries"
    
    journal_number = Column(String(50), unique=True, nullable=False)
    
    journal_date = Column(Date, nullable=False)
    journal_type = Column(Enum(JournalType), nullable=False)
    
    contract_group_id = Column(UUID(as_uuid=True), ForeignKey("contract_groups.id"))
    
    period_year = Column(String(10))
    period_month = Column(String(10))
    
    description = Column(Text)
    reference = Column(String(100))
    
    total_debit = Column(Numeric(15, 2), nullable=False)
    total_credit = Column(Numeric(15, 2), nullable=False)
    
    oci_policy = Column(String(10))
    
    posted_status = Column(Enum(PostingStatus), default=PostingStatus.DRAFT)
    posted_date = Column(Date)
    posted_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    approved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_date = Column(Date)
    
    reversal_of = Column(UUID(as_uuid=True), ForeignKey("journal_entries.id"))
    
    source_system = Column(String(50))
    source_document = Column(String(100))
    
    meta_data = Column(JSON, default={})
    
    contract_group = relationship("ContractGroup", back_populates="journal_entries")
    lines = relationship("JournalLine", back_populates="journal_entry", cascade="all, delete-orphan")

class JournalLine(BaseModel):
    __tablename__ = "journal_lines"
    
    journal_entry_id = Column(UUID(as_uuid=True), ForeignKey("journal_entries.id"), nullable=False)
    
    line_number = Column(String(10), nullable=False)
    
    account_code = Column(String(50), nullable=False)
    account_name = Column(String(255))
    
    debit_amount = Column(Numeric(15, 2), default=0)
    credit_amount = Column(Numeric(15, 2), default=0)
    
    currency = Column(String(3), default="GHS")
    
    cost_center = Column(String(50))
    department = Column(String(50))
    project = Column(String(50))
    
    description = Column(Text)
    
    meta_data = Column(JSON, default={})
    
    journal_entry = relationship("JournalEntry", back_populates="lines")