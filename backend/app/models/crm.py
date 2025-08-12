from sqlalchemy import Column, String, Enum, Numeric, Date, ForeignKey, JSON, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class LeadStatus(str, enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    UNQUALIFIED = "unqualified"
    CONVERTED = "converted"
    LOST = "lost"

class OpportunityStage(str, enum.Enum):
    PROSPECTING = "prospecting"
    QUALIFICATION = "qualification"
    NEEDS_ANALYSIS = "needs_analysis"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"

class CampaignStatus(str, enum.Enum):
    PLANNED = "planned"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Lead(BaseModel):
    __tablename__ = "leads"
    
    lead_number = Column(String(50), unique=True, nullable=False)
    
    name = Column(String(255), nullable=False)
    company = Column(String(255))
    
    email = Column(String(255))
    phone = Column(String(50))
    mobile = Column(String(50))
    
    source = Column(String(100))
    source_campaign_id = Column(UUID(as_uuid=True), ForeignKey("campaigns.id"))
    
    status = Column(Enum(LeadStatus), default=LeadStatus.NEW)
    
    rating = Column(String(20))
    score = Column(Numeric(5, 2))
    
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    
    products_interested = Column(JSON, default=[])
    
    last_contact_date = Column(Date)
    next_follow_up = Column(Date)
    
    notes = Column(Text)
    
    converted_party_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"))
    converted_date = Column(Date)
    
    meta_data = Column(JSON, default={})
    
    opportunities = relationship("Opportunity", back_populates="lead")

class Opportunity(BaseModel):
    __tablename__ = "opportunities"
    
    opportunity_number = Column(String(50), unique=True, nullable=False)
    
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id"))
    party_id = Column(UUID(as_uuid=True), ForeignKey("parties.id"))
    
    name = Column(String(255), nullable=False)
    
    stage = Column(Enum(OpportunityStage), default=OpportunityStage.PROSPECTING)
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"))
    
    estimated_value = Column(Numeric(15, 2))
    probability = Column(Numeric(5, 2))
    weighted_value = Column(Numeric(15, 2))
    
    close_date = Column(Date)
    
    competitor_info = Column(JSON, default={})
    
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    
    quote_id = Column(UUID(as_uuid=True), ForeignKey("quotes.id"))
    policy_id = Column(UUID(as_uuid=True), ForeignKey("policies.id"))
    
    won_reason = Column(String(255))
    lost_reason = Column(String(255))
    
    meta_data = Column(JSON, default={})
    
    lead = relationship("Lead", back_populates="opportunities")

class Campaign(BaseModel):
    __tablename__ = "campaigns"
    
    campaign_code = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    campaign_type = Column(String(50))
    channel = Column(String(50))
    
    start_date = Column(Date)
    end_date = Column(Date)
    
    status = Column(Enum(CampaignStatus), default=CampaignStatus.PLANNED)
    
    budget = Column(Numeric(15, 2))
    actual_cost = Column(Numeric(15, 2), default=0)
    
    target_audience = Column(JSON, default={})
    target_leads = Column(String(10))
    actual_leads = Column(String(10), default="0")
    
    conversion_rate = Column(Numeric(5, 2))
    roi = Column(Numeric(10, 2))
    
    content = Column(JSON, default={})
    
    is_recurring = Column(Boolean, default=False)
    recurrence_pattern = Column(JSON, default={})
    
    meta_data = Column(JSON, default={})