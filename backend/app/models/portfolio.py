from sqlalchemy import Column, String, JSON, Boolean
from sqlalchemy.orm import relationship
from app.db.base import BaseModel

class Portfolio(BaseModel):
    __tablename__ = "portfolios"
    
    portfolio_code = Column(String(50), unique=True, nullable=False)
    portfolio_name = Column(String(255), nullable=False)
    description = Column(String(1000))
    
    line_of_business = Column(String(50))
    product_line = Column(String(50))
    
    is_active = Column(Boolean, default=True)
    
    ifrs17_model = Column(String(10))
    aggregation_level = Column(String(50))
    
    meta_data = Column(JSON, default={})
    
    contract_groups = relationship("ContractGroup", backref="portfolio")