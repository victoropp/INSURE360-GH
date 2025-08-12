from typing import List, Dict, Optional, Tuple
from datetime import date
from decimal import Decimal
import numpy as np
from scipy import stats
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.models.cashflow import Cashflow
from app.models.ifrs17 import RAParam, RAMethod
from app.models.contract_group import ContractGroup

logger = logging.getLogger(__name__)

class RiskAdjustmentService:
    
    async def calculate_risk_adjustment(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        cashflows: List[Cashflow],
        valuation_date: date,
        method: RAMethod = RAMethod.CONFIDENCE_LEVEL,
        confidence_level: float = 0.75
    ) -> Dict:
        """Calculate risk adjustment for non-financial risk"""
        
        if not cashflows:
            return {
                "risk_adjustment": Decimal(0),
                "method": method.value,
                "confidence_level": confidence_level,
                "details": {}
            }
        
        # Get or create RA parameters
        ra_params = await self._get_ra_params(
            db, contract_group.id, valuation_date, method, confidence_level
        )
        
        # Calculate based on method
        if method == RAMethod.CONFIDENCE_LEVEL:
            ra_amount = await self._confidence_level_method(
                cashflows, confidence_level
            )
        elif method == RAMethod.COST_OF_CAPITAL:
            ra_amount = await self._cost_of_capital_method(
                cashflows, ra_params
            )
        else:  # PERCENTILE
            ra_amount = await self._percentile_method(
                cashflows, confidence_level
            )
        
        # Store calculation
        ra_params.risk_adjustment_amount = ra_amount
        ra_params.assumptions = {
            "valuation_date": valuation_date.isoformat(),
            "cashflows_count": len(cashflows),
            "method": method.value,
            "confidence_level": confidence_level
        }
        
        await db.commit()
        
        return {
            "risk_adjustment": ra_amount,
            "method": method.value,
            "confidence_level": confidence_level,
            "ra_params_id": ra_params.id,
            "details": self._get_calculation_details(cashflows, ra_amount)
        }
    
    async def _get_ra_params(
        self,
        db: AsyncSession,
        group_id: str,
        valuation_date: date,
        method: RAMethod,
        confidence_level: float
    ) -> RAParam:
        """Get or create risk adjustment parameters"""
        
        result = await db.execute(
            select(RAParam).where(
                RAParam.contract_group_id == group_id,
                RAParam.effective_date <= valuation_date
            ).order_by(RAParam.effective_date.desc())
        )
        
        ra_params = result.scalar_one_or_none()
        
        if not ra_params:
            ra_params = RAParam(
                contract_group_id=group_id,
                effective_date=valuation_date,
                method=method,
                confidence_level=Decimal(str(confidence_level)),
                cost_of_capital_rate=Decimal("0.06"),  # 6% default
                distribution_type="lognormal",
                distribution_params={
                    "mean": 1.0,
                    "std_dev": 0.2
                }
            )
            db.add(ra_params)
        
        return ra_params
    
    async def _confidence_level_method(
        self,
        cashflows: List[Cashflow],
        confidence_level: float
    ) -> Decimal:
        """Calculate RA using confidence level approach"""
        
        # Extract claim cashflows
        claim_amounts = [
            float(cf.amount) for cf in cashflows 
            if cf.cashflow_type.value == "claim"
        ]
        
        if not claim_amounts:
            return Decimal(0)
        
        # Calculate statistics
        mean_claims = np.mean(claim_amounts)
        std_claims = np.std(claim_amounts)
        
        # Assume lognormal distribution for claims
        if std_claims > 0:
            # Calculate parameters for lognormal
            cv = std_claims / mean_claims  # Coefficient of variation
            sigma = np.sqrt(np.log(1 + cv**2))
            mu = np.log(mean_claims) - 0.5 * sigma**2
            
            # Calculate VaR at confidence level
            var_amount = np.exp(mu + sigma * stats.norm.ppf(confidence_level))
            
            # Risk adjustment is difference between VaR and mean
            ra_amount = var_amount - mean_claims
        else:
            # No variability, use percentage of mean
            ra_amount = mean_claims * 0.1  # 10% margin
        
        return Decimal(str(max(0, ra_amount)))
    
    async def _cost_of_capital_method(
        self,
        cashflows: List[Cashflow],
        ra_params: RAParam
    ) -> Decimal:
        """Calculate RA using cost of capital approach"""
        
        # Get cost of capital rate
        coc_rate = float(ra_params.cost_of_capital_rate or Decimal("0.06"))
        
        # Calculate required capital for each period
        total_ra = Decimal(0)
        
        # Group cashflows by period
        period_cashflows = {}
        for cf in cashflows:
            period = cf.cashflow_date.year
            if period not in period_cashflows:
                period_cashflows[period] = []
            period_cashflows[period].append(cf)
        
        # Calculate capital requirement for each period
        for period, cfs in period_cashflows.items():
            period_claims = sum(
                float(cf.amount) for cf in cfs 
                if cf.cashflow_type.value == "claim"
            )
            
            # Simple capital requirement: percentage of claims
            capital_required = period_claims * 0.15  # 15% capital requirement
            
            # Cost of capital for this period
            coc_charge = capital_required * coc_rate
            
            # Discount if present value available
            if cfs[0].present_value:
                discount_factor = float(cfs[0].present_value / cfs[0].amount)
                coc_charge *= discount_factor
            
            total_ra += Decimal(str(coc_charge))
        
        return total_ra
    
    async def _percentile_method(
        self,
        cashflows: List[Cashflow],
        percentile: float
    ) -> Decimal:
        """Calculate RA using percentile approach"""
        
        # Similar to confidence level but simpler
        claim_amounts = [
            float(cf.amount) for cf in cashflows 
            if cf.cashflow_type.value == "claim"
        ]
        
        if not claim_amounts:
            return Decimal(0)
        
        # Calculate percentile
        percentile_value = np.percentile(claim_amounts, percentile * 100)
        mean_value = np.mean(claim_amounts)
        
        # Risk adjustment is excess over mean
        ra_amount = percentile_value - mean_value
        
        return Decimal(str(max(0, ra_amount)))
    
    def _get_calculation_details(
        self,
        cashflows: List[Cashflow],
        ra_amount: Decimal
    ) -> Dict:
        """Get detailed breakdown of RA calculation"""
        
        claim_cfs = [cf for cf in cashflows if cf.cashflow_type.value == "claim"]
        expense_cfs = [cf for cf in cashflows if cf.cashflow_type.value == "expense"]
        
        total_claims = sum(cf.amount for cf in claim_cfs)
        total_expenses = sum(cf.amount for cf in expense_cfs)
        
        return {
            "total_claims": float(total_claims),
            "total_expenses": float(total_expenses),
            "claim_count": len(claim_cfs),
            "expense_count": len(expense_cfs),
            "ra_percentage": float(ra_amount / (total_claims + total_expenses)) if (total_claims + total_expenses) > 0 else 0,
            "components": {
                "claim_risk": float(ra_amount * total_claims / (total_claims + total_expenses)) if (total_claims + total_expenses) > 0 else 0,
                "expense_risk": float(ra_amount * total_expenses / (total_claims + total_expenses)) if (total_claims + total_expenses) > 0 else 0
            }
        }
    
    async def calculate_ra_release(
        self,
        db: AsyncSession,
        opening_ra: Decimal,
        closing_ra: Decimal,
        services_provided_ratio: float
    ) -> Dict:
        """Calculate risk adjustment release for the period"""
        
        # Expected release based on services
        expected_release = opening_ra * Decimal(str(services_provided_ratio))
        
        # Actual change
        actual_change = opening_ra - closing_ra
        
        # Experience adjustment
        experience_adjustment = actual_change - expected_release
        
        return {
            "opening_ra": opening_ra,
            "closing_ra": closing_ra,
            "expected_release": expected_release,
            "actual_release": actual_change,
            "experience_adjustment": experience_adjustment,
            "release_to_revenue": expected_release,
            "release_to_experience": experience_adjustment
        }