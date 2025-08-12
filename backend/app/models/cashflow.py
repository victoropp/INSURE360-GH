from sqlalchemy import Column, String, Enum, Numeric, Date, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class CashflowType(str, enum.Enum):
    PREMIUM = "premium"
    CLAIM = "claim"
    EXPENSE = "expense"
    COMMISSION = "commission"
    TAX = "tax"
    ACQUISITION_COST = "acquisition_cost"
    MAINTENANCE_COST = "maintenance_cost"
    INVESTMENT_RETURN = "investment_return"
    REINSURANCE_PREMIUM = "reinsurance_premium"
    REINSURANCE_RECOVERY = "reinsurance_recovery"

class Cashflow(BaseModel):
    __tablename__ = "cashflows"
    
    policy_id = Column(UUID(as_uuid=True), ForeignKey("policies.id"))
    contract_group_id = Column(UUID(as_uuid=True), ForeignKey("contract_groups.id"), nullable=False)
    
    cashflow_date = Column(Date, nullable=False)
    cashflow_type = Column(Enum(CashflowType), nullable=False)
    
    amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), default="GHS")
    
    period_year = Column(Integer)
    period_month = Column(Integer)
    
    time_to_maturity = Column(Numeric(10, 4))
    discount_rate = Column(Numeric(10, 6))
    present_value = Column(Numeric(15, 2))
    
    is_actual = Column(String(10), default="estimated")
    source_system = Column(String(50))
    source_reference = Column(String(100))
    
    curve_id = Column(UUID(as_uuid=True), ForeignKey("curves.id"))
    
    policy = relationship("Policy", back_populates="cashflows")
    contract_group = relationship("ContractGroup", back_populates="cashflows")
    curve = relationship("Curve")