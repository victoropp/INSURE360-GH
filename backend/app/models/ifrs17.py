from sqlalchemy import Column, String, Enum, Numeric, Date, ForeignKey, JSON
try:
    from sqlalchemy.dialects.postgresql import UUID
except ImportError:
    from sqlalchemy import String as UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class RAMethod(str, enum.Enum):
    CONFIDENCE_LEVEL = "confidence_level"
    COST_OF_CAPITAL = "cost_of_capital"
    PERCENTILE = "percentile"

class CurveType(str, enum.Enum):
    DISCOUNT = "discount"
    FORWARD = "forward"
    SPOT = "spot"
    SWAP = "swap"

class IFRS17Model(str, enum.Enum):
    GMM = "GMM"
    PAA = "PAA"
    VFA = "VFA"

class CSM(BaseModel):
    __tablename__ = "csm_records"
    
    contract_group_id = Column(UUID(as_uuid=True), ForeignKey("contract_groups.id"), nullable=False)
    reporting_date = Column(Date, nullable=False)
    
    opening_csm = Column(Numeric(15, 2), default=0)
    
    new_contracts = Column(Numeric(15, 2), default=0)
    
    interest_accretion = Column(Numeric(15, 2), default=0)
    locked_in_rate = Column(Numeric(10, 6))
    
    experience_adjustment = Column(Numeric(15, 2), default=0)
    assumption_changes = Column(Numeric(15, 2), default=0)
    
    services_provided = Column(Numeric(15, 2), default=0)
    coverage_units_current = Column(Numeric(15, 4))
    coverage_units_remaining = Column(Numeric(15, 4))
    
    fx_changes = Column(Numeric(15, 2), default=0)
    other_adjustments = Column(Numeric(15, 2), default=0)
    
    closing_csm = Column(Numeric(15, 2), default=0)
    
    loss_component = Column(Numeric(15, 2), default=0)
    loss_recovery_component = Column(Numeric(15, 2), default=0)
    
    meta_data = Column(JSON, default={})
    
    contract_group = relationship("ContractGroup", back_populates="csm_records")

class RAParam(BaseModel):
    __tablename__ = "ra_params"
    
    contract_group_id = Column(UUID(as_uuid=True), ForeignKey("contract_groups.id"))
    effective_date = Column(Date, nullable=False)
    
    method = Column(Enum(RAMethod), nullable=False)
    confidence_level = Column(Numeric(5, 4))
    cost_of_capital_rate = Column(Numeric(10, 6))
    
    distribution_type = Column(String(50))
    distribution_params = Column(JSON, default={})
    
    risk_adjustment_amount = Column(Numeric(15, 2))
    
    assumptions = Column(JSON, default={})
    meta_data = Column(JSON, default={})

class Curve(BaseModel):
    __tablename__ = "curves"
    
    curve_type = Column(Enum(CurveType), nullable=False)
    curve_name = Column(String(100))
    as_of_date = Column(Date, nullable=False)
    
    currency = Column(String(3), default="GHS")
    
    term_structure = Column(JSON, nullable=False)
    
    source = Column(String(100))
    is_risk_free = Column(String(10), default="true")
    credit_spread = Column(Numeric(10, 6))
    
    meta_data = Column(JSON, default={})