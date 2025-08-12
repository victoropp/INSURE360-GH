from sqlalchemy import Column, String, Enum, Numeric, Date, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class TreatyType(str, enum.Enum):
    QUOTA_SHARE = "quota_share"
    SURPLUS = "surplus"
    EXCESS_OF_LOSS = "excess_of_loss"
    STOP_LOSS = "stop_loss"
    FACULTATIVE = "facultative"

class ReinsuranceHeld(BaseModel):
    __tablename__ = "reinsurance_held"
    
    treaty_code = Column(String(50), unique=True, nullable=False)
    treaty_name = Column(String(255))
    
    treaty_type = Column(Enum(TreatyType), nullable=False)
    
    reinsurer_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"))
    broker_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"))
    
    effective_from = Column(Date, nullable=False)
    effective_to = Column(Date, nullable=False)
    
    share_percentage = Column(Numeric(5, 2))
    
    retention_limit = Column(Numeric(15, 2))
    cession_limit = Column(Numeric(15, 2))
    event_limit = Column(Numeric(15, 2))
    aggregate_limit = Column(Numeric(15, 2))
    
    premium_rate = Column(Numeric(10, 6))
    commission_rate = Column(Numeric(5, 4))
    profit_commission_rate = Column(Numeric(5, 4))
    
    minimum_premium = Column(Numeric(15, 2))
    deposit_premium = Column(Numeric(15, 2))
    
    reinstatements = Column(String(10))
    reinstatement_premium_rate = Column(Numeric(5, 4))
    
    lines_of_business = Column(JSON, default=[])
    territories = Column(JSON, default=[])
    exclusions = Column(JSON, default=[])
    
    is_active = Column(String(10), default="true")
    
    meta_data = Column(JSON, default={})

class ReinsuranceCession(BaseModel):
    __tablename__ = "reinsurance_cessions"
    
    policy_id = Column(UUID(as_uuid=True), ForeignKey("policies.id"), nullable=False)
    treaty_id = Column(UUID(as_uuid=True), ForeignKey("reinsurance_held.id"), nullable=False)
    
    cession_date = Column(Date, nullable=False)
    
    sum_insured_ceded = Column(Numeric(15, 2))
    premium_ceded = Column(Numeric(15, 2))
    commission_received = Column(Numeric(15, 2))
    
    claim_recovery_amount = Column(Numeric(15, 2), default=0)
    recovery_status = Column(String(50))
    
    meta_data = Column(JSON, default={})