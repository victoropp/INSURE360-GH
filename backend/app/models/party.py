from sqlalchemy import Column, String, Enum, JSON, Boolean
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class PartyType(str, enum.Enum):
    INDIVIDUAL = "individual"
    CORPORATE = "corporate"
    AGENT = "agent"
    BROKER = "broker"
    REINSURER = "reinsurer"

class Party(BaseModel):
    __tablename__ = "parties"
    
    party_type = Column(Enum(PartyType), nullable=False)
    name = Column(String(255), nullable=False)
    legal_name = Column(String(255))
    tax_id = Column(String(50))
    registration_number = Column(String(50))
    
    email = Column(String(255))
    phone = Column(String(50))
    mobile = Column(String(50))
    
    address_line1 = Column(String(255))
    address_line2 = Column(String(255))
    city = Column(String(100))
    region = Column(String(100))
    postal_code = Column(String(20))
    country = Column(String(2), default="GH")
    
    is_active = Column(Boolean, default=True)
    meta_data = Column(JSON, default={})
    
    kyc_status = Column(String(50), default="pending")
    kyc_date = Column(String(50))
    risk_rating = Column(String(20))
    
    policies = relationship("Policy", back_populates="policyholder", foreign_keys="Policy.policyholder_id")
    quotes = relationship("Quote", back_populates="party", foreign_keys="Quote.party_id")
    claims = relationship("Claim", back_populates="claimant", foreign_keys="Claim.claimant_id")