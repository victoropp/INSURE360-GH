from typing import Optional, Dict, List
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field, validator
from uuid import UUID

from app.models.operations import QuoteStatus

class QuoteBase(BaseModel):
    product_id: UUID
    party_id: UUID
    agent_id: Optional[UUID] = None
    sum_insured: Decimal = Field(..., gt=0)
    risk_details: Dict = Field(default_factory=dict)
    valid_from: Optional[date] = None
    valid_until: Optional[date] = None

class QuoteCreate(QuoteBase):
    pass

class QuoteUpdate(BaseModel):
    sum_insured: Optional[Decimal] = Field(None, gt=0)
    risk_details: Optional[Dict] = None
    status: Optional[QuoteStatus] = None
    valid_until: Optional[date] = None

class QuoteResponse(QuoteBase):
    id: UUID
    quote_number: str
    status: QuoteStatus
    premium_indicative: Decimal
    premium_final: Optional[Decimal]
    rating_factors: Dict
    discounts_applied: List[Dict]
    loadings_applied: List[Dict]
    converted_policy_id: Optional[UUID]
    created_at: date
    updated_at: date
    
    class Config:
        orm_mode = True
        use_enum_values = True