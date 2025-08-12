from sqlalchemy import Column, String, Enum, JSON, Boolean, Numeric, Date, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class PolicyStatus(str, enum.Enum):
    QUOTE = "quote"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    RENEWED = "renewed"

class Policy(BaseModel):
    __tablename__ = "policies"
    
    policy_number = Column(String(50), unique=True, nullable=False)
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    policyholder_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"))
    
    inception_date = Column(Date, nullable=False)
    expiry_date = Column(Date, nullable=False)
    effective_date = Column(Date)
    
    status = Column(Enum(PolicyStatus), default=PolicyStatus.QUOTE)
    
    sum_insured = Column(Numeric(15, 2), nullable=False)
    premium = Column(Numeric(15, 2), nullable=False)
    tax_amount = Column(Numeric(15, 2), default=0)
    commission_amount = Column(Numeric(15, 2), default=0)
    
    payment_frequency = Column(String(20), default="annual")
    payment_method = Column(String(50))
    
    risk_details = Column(JSON, default={})
    coverage_details = Column(JSON, default={})
    endorsements = Column(JSON, default=[])
    
    previous_policy_id = Column(UUID(as_uuid=True), ForeignKey("policies.id"))
    
    contract_group_id = Column(UUID(as_uuid=True), ForeignKey("contract_groups.id"))
    
    is_reinsured = Column(Boolean, default=False)
    reinsurance_details = Column(JSON, default={})
    
    meta_data = Column(JSON, default={})
    
    product = relationship("Product", back_populates="policies")
    policyholder = relationship("Party", back_populates="policies", foreign_keys=[policyholder_id])
    agent = relationship("Party", foreign_keys=[agent_id])
    contract_group = relationship("ContractGroup", back_populates="policies")
    cashflows = relationship("Cashflow", back_populates="policy")
    claims = relationship("Claim", back_populates="policy")
    billings = relationship("Billing", back_populates="policy")