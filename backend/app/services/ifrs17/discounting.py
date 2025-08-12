from typing import List, Dict, Tuple, Optional
from datetime import date, datetime
from decimal import Decimal
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging

from app.models.cashflow import Cashflow
from app.models.ifrs17 import Curve, CurveType

logger = logging.getLogger(__name__)

class DiscountingService:
    
    async def calculate_present_value(
        self,
        db: AsyncSession,
        cashflows: List[Cashflow],
        valuation_date: date,
        curve_id: Optional[str] = None
    ) -> Dict:
        
        if not cashflows:
            return {
                "present_value": Decimal(0),
                "undiscounted_total": Decimal(0),
                "discount_impact": Decimal(0),
                "weighted_duration": 0
            }
        
        curve = await self._get_discount_curve(db, valuation_date, curve_id)
        
        total_pv = Decimal(0)
        total_undiscounted = Decimal(0)
        weighted_duration = Decimal(0)
        
        for cf in cashflows:
            time_to_payment = self._calculate_time_to_payment(
                valuation_date, cf.cashflow_date
            )
            
            discount_factor = self._get_discount_factor(
                curve, time_to_payment
            )
            
            pv = cf.amount * Decimal(str(discount_factor))
            total_pv += pv
            total_undiscounted += cf.amount
            
            weighted_duration += pv * Decimal(str(time_to_payment))
            
            cf.time_to_maturity = Decimal(str(time_to_payment))
            cf.discount_rate = self._get_spot_rate(curve, time_to_payment)
            cf.present_value = pv
        
        if total_pv != 0:
            weighted_duration = weighted_duration / total_pv
        
        return {
            "present_value": total_pv,
            "undiscounted_total": total_undiscounted,
            "discount_impact": total_undiscounted - total_pv,
            "weighted_duration": float(weighted_duration),
            "curve_used": curve.id if curve else None
        }
    
    async def _get_discount_curve(
        self,
        db: AsyncSession,
        valuation_date: date,
        curve_id: Optional[str] = None
    ) -> Optional[Curve]:
        
        if curve_id:
            curve = await db.get(Curve, curve_id)
            if curve:
                return curve
        
        result = await db.execute(
            select(Curve).where(
                and_(
                    Curve.curve_type == CurveType.DISCOUNT,
                    Curve.as_of_date <= valuation_date,
                    Curve.is_risk_free == "true"
                )
            ).order_by(Curve.as_of_date.desc())
        )
        
        curve = result.scalar_one_or_none()
        
        if not curve:
            curve = self._create_default_curve(valuation_date)
            db.add(curve)
            await db.commit()
        
        return curve
    
    def _create_default_curve(self, valuation_date: date) -> Curve:
        
        default_rates = {
            0.25: 0.03,
            0.5: 0.032,
            1.0: 0.035,
            2.0: 0.038,
            3.0: 0.040,
            5.0: 0.042,
            7.0: 0.043,
            10.0: 0.045,
            15.0: 0.046,
            20.0: 0.047,
            30.0: 0.048
        }
        
        return Curve(
            curve_type=CurveType.DISCOUNT,
            curve_name="Default Risk-Free Curve",
            as_of_date=valuation_date,
            currency="GHS",
            term_structure=default_rates,
            source="System Generated",
            is_risk_free="true"
        )
    
    def _calculate_time_to_payment(
        self,
        valuation_date: date,
        payment_date: date
    ) -> float:
        
        days_diff = (payment_date - valuation_date).days
        return max(0, days_diff / 365.25)
    
    def _get_discount_factor(
        self,
        curve: Curve,
        time_years: float
    ) -> float:
        
        if time_years <= 0:
            return 1.0
        
        spot_rate = self._interpolate_rate(
            curve.term_structure,
            time_years
        )
        
        return 1 / ((1 + spot_rate) ** time_years)
    
    def _get_spot_rate(
        self,
        curve: Curve,
        time_years: float
    ) -> Decimal:
        
        if time_years <= 0:
            return Decimal(0)
        
        rate = self._interpolate_rate(
            curve.term_structure,
            time_years
        )
        
        return Decimal(str(rate))
    
    def _interpolate_rate(
        self,
        term_structure: Dict,
        target_term: float
    ) -> float:
        
        terms = sorted([float(k) for k in term_structure.keys()])
        rates = [term_structure[str(t) if str(t) in term_structure else t] for t in terms]
        
        if target_term <= terms[0]:
            return rates[0]
        if target_term >= terms[-1]:
            return rates[-1]
        
        return float(np.interp(target_term, terms, rates))
    
    async def calculate_forward_rate(
        self,
        db: AsyncSession,
        start_term: float,
        end_term: float,
        valuation_date: date,
        curve_id: Optional[str] = None
    ) -> float:
        
        curve = await self._get_discount_curve(db, valuation_date, curve_id)
        
        spot_rate_start = self._interpolate_rate(curve.term_structure, start_term)
        spot_rate_end = self._interpolate_rate(curve.term_structure, end_term)
        
        if start_term == 0:
            return spot_rate_end
        
        forward_rate = (
            ((1 + spot_rate_end) ** end_term) /
            ((1 + spot_rate_start) ** start_term)
        ) ** (1 / (end_term - start_term)) - 1
        
        return forward_rate
    
    async def calculate_finance_income(
        self,
        db: AsyncSession,
        opening_liability: Decimal,
        locked_in_rate: float,
        period_fraction: float = 1.0
    ) -> Decimal:
        
        finance_income = opening_liability * Decimal(str(locked_in_rate * period_fraction))
        return finance_income