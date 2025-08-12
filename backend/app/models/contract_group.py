from sqlalchemy import Column, String, Enum, JSON, Boolean, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class OnerousFlag(str, enum.Enum):
    NON_ONEROUS = "non_onerous"
    ONEROUS = "onerous"
    LOSS_MAKING = "loss_making"

class AggregationBasis(str, enum.Enum):
    ANNUAL_COHORT = "annual_cohort"
    QUARTERLY_COHORT = "quarterly_cohort"
    MONTHLY_COHORT = "monthly_cohort"

class ContractGroup(BaseModel):
    __tablename__ = "contract_groups"
    
    group_code = Column(String(100), unique=True, nullable=False)
    portfolio_id = Column(UUID(as_uuid=True), ForeignKey("portfolios.id"), nullable=False)
    
    annual_cohort_year = Column(Integer, nullable=False)
    inception_period = Column(String(20))
    
    onerous_flag = Column(Enum(OnerousFlag), default=OnerousFlag.NON_ONEROUS)
    aggregation_basis = Column(Enum(AggregationBasis), default=AggregationBasis.ANNUAL_COHORT)
    
    ifrs17_model = Column(String(10), nullable=False)
    
    coverage_units_method = Column(String(50), default="sum_insured")
    total_coverage_units = Column(JSON, default={})
    
    locked_in_assumptions = Column(JSON, default={})
    current_assumptions = Column(JSON, default={})
    
    is_closed = Column(Boolean, default=False)
    closure_date = Column(String(50))
    
    meta_data = Column(JSON, default={})
    
    policies = relationship("Policy", back_populates="contract_group")
    cashflows = relationship("Cashflow", back_populates="contract_group")
    csm_records = relationship("CSM", back_populates="contract_group")
    journal_entries = relationship("JournalEntry", back_populates="contract_group")