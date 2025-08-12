from sqlalchemy import Column, String, Enum, Numeric, Date, ForeignKey, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class QuoteStatus(str, enum.Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    CONVERTED = "converted"

class UWDecisionType(str, enum.Enum):
    ACCEPT = "accept"
    ACCEPT_WITH_CONDITIONS = "accept_with_conditions"
    REFER = "refer"
    DECLINE = "decline"

class ClaimStatus(str, enum.Enum):
    FNOL = "fnol"
    REGISTERED = "registered"
    UNDER_INVESTIGATION = "under_investigation"
    APPROVED = "approved"
    REJECTED = "rejected"
    SETTLED = "settled"
    CLOSED = "closed"
    REOPENED = "reopened"

class BillingStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    PARTIALLY_PAID = "partially_paid"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"

class Quote(BaseModel):
    __tablename__ = "quotes"
    
    quote_number = Column(String(50), unique=True, nullable=False)
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    party_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"))
    
    status = Column(Enum(QuoteStatus), default=QuoteStatus.DRAFT)
    
    sum_insured = Column(Numeric(15, 2))
    premium_indicative = Column(Numeric(15, 2))
    premium_final = Column(Numeric(15, 2))
    
    valid_from = Column(Date)
    valid_until = Column(Date)
    
    risk_details = Column(JSON, default={})
    rating_factors = Column(JSON, default={})
    discounts_applied = Column(JSON, default=[])
    loadings_applied = Column(JSON, default=[])
    
    converted_policy_id = Column(UUID(as_uuid=True), ForeignKey("policies.id"))
    
    meta_data = Column(JSON, default={})
    
    product = relationship("Product", back_populates="quotes")
    party = relationship("Party", back_populates="quotes")
    uw_decisions = relationship("UWDecision", back_populates="quote")

class UWDecision(BaseModel):
    __tablename__ = "uw_decisions"
    
    quote_id = Column(UUID(as_uuid=True), ForeignKey("quotes.id"), nullable=False)
    policy_id = Column(UUID(as_uuid=True), ForeignKey("policies.id"))
    
    decision = Column(Enum(UWDecisionType), nullable=False)
    reason = Column(Text)
    conditions = Column(JSON, default=[])
    
    underwriter_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    decision_date = Column(Date)
    
    risk_score = Column(Numeric(5, 2))
    risk_factors = Column(JSON, default={})
    
    medical_required = Column(String(10), default="false")
    inspection_required = Column(String(10), default="false")
    
    meta_data = Column(JSON, default={})
    
    quote = relationship("Quote", back_populates="uw_decisions")

class Claim(BaseModel):
    __tablename__ = "claims"
    
    claim_number = Column(String(50), unique=True, nullable=False)
    
    policy_id = Column(UUID(as_uuid=True), ForeignKey("policies.id"), nullable=False)
    claimant_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"), nullable=False)
    
    status = Column(Enum(ClaimStatus), default=ClaimStatus.FNOL)
    
    loss_date = Column(Date, nullable=False)
    notification_date = Column(Date, nullable=False)
    
    description = Column(Text)
    cause_of_loss = Column(String(100))
    location = Column(String(255))
    
    claimed_amount = Column(Numeric(15, 2))
    approved_amount = Column(Numeric(15, 2))
    paid_amount = Column(Numeric(15, 2), default=0)
    
    excess_amount = Column(Numeric(15, 2), default=0)
    
    adjuster_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    investigation_notes = Column(Text)
    
    fraud_indicator = Column(String(10), default="false")
    fraud_score = Column(Numeric(5, 2))
    
    documents = Column(JSON, default=[])
    meta_data = Column(JSON, default={})
    
    policy = relationship("Policy", back_populates="claims")
    claimant = relationship("Party", back_populates="claims")
    reserves = relationship("Reserve", back_populates="claim")

class Reserve(BaseModel):
    __tablename__ = "reserves"
    
    claim_id = Column(UUID(as_uuid=True), ForeignKey("claims.id"), nullable=False)
    
    reserve_type = Column(String(50))
    amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), default="GHS")
    
    effective_date = Column(Date)
    release_date = Column(Date)
    
    basis = Column(String(100))
    confidence_level = Column(Numeric(5, 2))
    
    meta_data = Column(JSON, default={})
    
    claim = relationship("Claim", back_populates="reserves")

class Billing(BaseModel):
    __tablename__ = "billings"
    
    bill_number = Column(String(50), unique=True, nullable=False)
    
    policy_id = Column(UUID(as_uuid=True), ForeignKey("policies.id"), nullable=False)
    
    status = Column(Enum(BillingStatus), default=BillingStatus.PENDING)
    
    amount = Column(Numeric(15, 2), nullable=False)
    tax_amount = Column(Numeric(15, 2), default=0)
    total_amount = Column(Numeric(15, 2), nullable=False)
    
    due_date = Column(Date)
    bill_date = Column(Date)
    
    payment_method = Column(String(50))
    payment_reference = Column(String(100))
    payment_date = Column(Date)
    
    installment_number = Column(String(10))
    total_installments = Column(String(10))
    
    meta_data = Column(JSON, default={})
    
    policy = relationship("Policy", back_populates="billings")