from typing import List, Optional
from datetime import date, datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging

from app.db.session import get_db
from app.models.operations import Quote, QuoteStatus
from app.models.product import Product
from app.models.party import Party
from app.schemas.quote import QuoteCreate, QuoteResponse, QuoteUpdate
from app.services.operations.pricing import PricingService
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter()
logger = logging.getLogger(__name__)
pricing_service = PricingService()

@router.post("/", response_model=QuoteResponse)
async def create_quote(
    quote_data: QuoteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new insurance quote"""
    
    # Verify product exists
    product = await db.get(Product, quote_data.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Verify party exists
    party = await db.get(Party, quote_data.party_id)
    if not party:
        raise HTTPException(status_code=404, detail="Party not found")
    
    # Calculate premium
    premium_result = await pricing_service.calculate_premium(
        db,
        product,
        quote_data.sum_insured,
        quote_data.risk_details
    )
    
    # Generate quote number
    quote_number = await _generate_quote_number(db)
    
    # Create quote
    quote = Quote(
        quote_number=quote_number,
        product_id=quote_data.product_id,
        party_id=quote_data.party_id,
        agent_id=quote_data.agent_id,
        status=QuoteStatus.DRAFT,
        sum_insured=quote_data.sum_insured,
        premium_indicative=premium_result["base_premium"],
        premium_final=premium_result["total_premium"],
        valid_from=quote_data.valid_from or date.today(),
        valid_until=quote_data.valid_until or date.today().replace(day=date.today().day + 30),
        risk_details=quote_data.risk_details,
        rating_factors=premium_result["rating_factors"],
        discounts_applied=premium_result["discounts"],
        loadings_applied=premium_result["loadings"],
        created_by=str(current_user.id)
    )
    
    db.add(quote)
    await db.commit()
    await db.refresh(quote)
    
    return quote

@router.get("/{quote_id}", response_model=QuoteResponse)
async def get_quote(
    quote_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific quote by ID"""
    
    quote = await db.get(Quote, quote_id)
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    
    return quote

@router.get("/", response_model=List[QuoteResponse])
async def list_quotes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[QuoteStatus] = None,
    party_id: Optional[str] = None,
    product_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List quotes with optional filters"""
    
    query = select(Quote)
    
    conditions = []
    if status:
        conditions.append(Quote.status == status)
    if party_id:
        conditions.append(Quote.party_id == party_id)
    if product_id:
        conditions.append(Quote.product_id == product_id)
    
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    quotes = result.scalars().all()
    
    return quotes

@router.put("/{quote_id}", response_model=QuoteResponse)
async def update_quote(
    quote_id: str,
    quote_update: QuoteUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a quote"""
    
    quote = await db.get(Quote, quote_id)
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    
    # Check if quote is still editable
    if quote.status in [QuoteStatus.CONVERTED, QuoteStatus.EXPIRED]:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot update quote with status {quote.status}"
        )
    
    # Update fields
    update_data = quote_update.dict(exclude_unset=True)
    
    # Recalculate premium if sum insured or risk details changed
    if "sum_insured" in update_data or "risk_details" in update_data:
        product = await db.get(Product, quote.product_id)
        premium_result = await pricing_service.calculate_premium(
            db,
            product,
            update_data.get("sum_insured", quote.sum_insured),
            update_data.get("risk_details", quote.risk_details)
        )
        update_data["premium_final"] = premium_result["total_premium"]
        update_data["rating_factors"] = premium_result["rating_factors"]
    
    for field, value in update_data.items():
        setattr(quote, field, value)
    
    quote.updated_by = str(current_user.id)
    quote.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(quote)
    
    return quote

@router.post("/{quote_id}/submit", response_model=QuoteResponse)
async def submit_quote(
    quote_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit a quote for underwriting review"""
    
    quote = await db.get(Quote, quote_id)
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    
    if quote.status != QuoteStatus.DRAFT:
        raise HTTPException(
            status_code=400,
            detail=f"Can only submit quotes in DRAFT status"
        )
    
    quote.status = QuoteStatus.SUBMITTED
    quote.updated_by = str(current_user.id)
    quote.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(quote)
    
    # TODO: Trigger underwriting workflow
    
    return quote

@router.post("/{quote_id}/convert", response_model=dict)
async def convert_quote_to_policy(
    quote_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Convert an approved quote to a policy"""
    
    quote = await db.get(Quote, quote_id)
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    
    if quote.status != QuoteStatus.APPROVED:
        raise HTTPException(
            status_code=400,
            detail="Can only convert approved quotes"
        )
    
    # Create policy from quote
    from app.services.operations.policy import PolicyService
    policy_service = PolicyService()
    
    policy = await policy_service.create_policy_from_quote(db, quote, current_user)
    
    # Update quote status
    quote.status = QuoteStatus.CONVERTED
    quote.converted_policy_id = policy.id
    quote.updated_by = str(current_user.id)
    quote.updated_at = datetime.utcnow()
    
    await db.commit()
    
    return {
        "message": "Quote converted successfully",
        "policy_id": str(policy.id),
        "policy_number": policy.policy_number
    }

async def _generate_quote_number(db: AsyncSession) -> str:
    """Generate unique quote number"""
    
    import random
    import string
    
    while True:
        # Format: QT-YYYYMM-XXXXX
        quote_number = f"QT-{datetime.now().strftime('%Y%m')}-{''.join(random.choices(string.digits, k=5))}"
        
        # Check if exists
        result = await db.execute(
            select(Quote).where(Quote.quote_number == quote_number)
        )
        if not result.scalar_one_or_none():
            return quote_number