from sqlalchemy import Column, String, Enum, JSON, Boolean, Numeric, Integer
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class LineOfBusiness(str, enum.Enum):
    MOTOR = "motor"
    PROPERTY = "property"
    LIABILITY = "liability"
    MARINE = "marine"
    AVIATION = "aviation"
    HEALTH = "health"
    LIFE = "life"
    ANNUITY = "annuity"
    PENSION = "pension"

class IFRS17Model(str, enum.Enum):
    GMM = "GMM"
    PAA = "PAA"
    VFA = "VFA"

class Product(BaseModel):
    __tablename__ = "products"
    
    code = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(String(1000))
    
    line_of_business = Column(Enum(LineOfBusiness), nullable=False)
    ifrs17_model = Column(Enum(IFRS17Model), nullable=False)
    
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    
    min_sum_insured = Column(Numeric(15, 2))
    max_sum_insured = Column(Numeric(15, 2))
    min_premium = Column(Numeric(15, 2))
    
    pricing_rules = Column(JSON, default={})
    underwriting_rules = Column(JSON, default={})
    coverage_rules = Column(JSON, default={})
    exclusions = Column(JSON, default=[])
    
    commission_rate = Column(Numeric(5, 4))
    tax_rate = Column(Numeric(5, 4))
    
    requires_medical = Column(Boolean, default=False)
    requires_inspection = Column(Boolean, default=False)
    
    meta_data = Column(JSON, default={})
    
    policies = relationship("Policy", back_populates="product")
    quotes = relationship("Quote", back_populates="product")