from typing import List, Dict, Optional
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging

from app.models.contract_group import ContractGroup
from app.models.cashflow import Cashflow
from app.models.ifrs17 import CSM as CSMModel
from app.services.ifrs17.discounting import DiscountingService
from app.services.ifrs17.risk_adjustment import RiskAdjustmentService

logger = logging.getLogger(__name__)

class CSMService:
    
    def __init__(self):
        self.discounting_service = DiscountingService()
        self.ra_service = RiskAdjustmentService()
    
    async def initialize_csm(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        cashflows: List[Cashflow],
        valuation_date: date
    ) -> CSMModel:
        """Initialize CSM at initial recognition"""
        
        # Calculate present value of fulfilment cash flows
        pv_result = await self.discounting_service.calculate_present_value(
            db, cashflows, valuation_date
        )
        
        # Separate inflows and outflows
        premium_cashflows = [cf for cf in cashflows if cf.cashflow_type.value == "premium"]
        claim_expense_cashflows = [
            cf for cf in cashflows 
            if cf.cashflow_type.value in ["claim", "expense", "commission"]
        ]
        
        # Calculate PV for each component
        pv_premiums = await self.discounting_service.calculate_present_value(
            db, premium_cashflows, valuation_date
        )
        pv_claims_expenses = await self.discounting_service.calculate_present_value(
            db, claim_expense_cashflows, valuation_date
        )
        
        # Calculate risk adjustment
        ra_result = await self.ra_service.calculate_risk_adjustment(
            db, contract_group, claim_expense_cashflows, valuation_date
        )
        
        # Calculate initial CSM
        pv_inflows = pv_premiums["present_value"]
        pv_outflows = pv_claims_expenses["present_value"]
        risk_adjustment = ra_result["risk_adjustment"]
        
        # CSM = PV(premiums) - PV(claims+expenses) - RA
        initial_csm = pv_inflows - pv_outflows - risk_adjustment
        
        # Check for onerous contract
        if initial_csm < 0:
            loss_component = abs(initial_csm)
            initial_csm = Decimal(0)
            logger.info(f"Onerous contract detected for group {contract_group.group_code}: Loss {loss_component}")
        else:
            loss_component = Decimal(0)
        
        # Get locked-in rate
        locked_in_rate = await self._get_locked_in_rate(db, valuation_date)
        
        # Create CSM record
        csm_record = CSMModel(
            contract_group_id=contract_group.id,
            reporting_date=valuation_date,
            opening_csm=Decimal(0),  # First record
            new_contracts=initial_csm,
            interest_accretion=Decimal(0),
            locked_in_rate=locked_in_rate,
            experience_adjustment=Decimal(0),
            assumption_changes=Decimal(0),
            services_provided=Decimal(0),
            coverage_units_current=Decimal(0),
            coverage_units_remaining=await self._calculate_coverage_units(db, contract_group, valuation_date),
            closing_csm=initial_csm,
            loss_component=loss_component,
            meta_data={
                "pv_premiums": float(pv_inflows),
                "pv_outflows": float(pv_outflows),
                "risk_adjustment": float(risk_adjustment),
                "initial_recognition": True
            }
        )
        
        db.add(csm_record)
        await db.commit()
        
        return csm_record
    
    async def rollforward_csm(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date,
        new_cashflows: Optional[List[Cashflow]] = None
    ) -> CSMModel:
        """Perform CSM rollforward for a period"""
        
        # Get previous CSM record
        previous_csm = await self._get_latest_csm(db, contract_group.id, reporting_date)
        
        if not previous_csm:
            raise ValueError(f"No previous CSM record found for group {contract_group.group_code}")
        
        opening_csm = previous_csm.closing_csm
        locked_in_rate = previous_csm.locked_in_rate
        
        # Calculate interest accretion
        interest_accretion = opening_csm * locked_in_rate
        
        # Calculate experience adjustments
        experience_adjustment = await self._calculate_experience_adjustment(
            db, contract_group, reporting_date, new_cashflows
        )
        
        # Calculate assumption changes
        assumption_changes = await self._calculate_assumption_changes(
            db, contract_group, reporting_date
        )
        
        # Calculate coverage units
        coverage_units_current = await self._calculate_current_period_coverage_units(
            db, contract_group, reporting_date
        )
        coverage_units_remaining = await self._calculate_coverage_units(
            db, contract_group, reporting_date
        )
        
        # Calculate services provided (CSM release)
        csm_before_release = (
            opening_csm + 
            interest_accretion + 
            experience_adjustment + 
            assumption_changes
        )
        
        if coverage_units_remaining > 0:
            release_ratio = coverage_units_current / (coverage_units_current + coverage_units_remaining)
            services_provided = csm_before_release * Decimal(str(release_ratio))
        else:
            services_provided = csm_before_release  # Release all remaining CSM
        
        # Calculate closing CSM
        closing_csm = csm_before_release - services_provided
        
        # Handle new contracts if any
        new_contracts_csm = Decimal(0)
        if new_cashflows:
            new_contracts_result = await self._calculate_new_contracts_adjustment(
                db, contract_group, new_cashflows, reporting_date
            )
            new_contracts_csm = new_contracts_result["csm_adjustment"]
        
        closing_csm += new_contracts_csm
        
        # Create new CSM record
        csm_record = CSMModel(
            contract_group_id=contract_group.id,
            reporting_date=reporting_date,
            opening_csm=opening_csm,
            new_contracts=new_contracts_csm,
            interest_accretion=interest_accretion,
            locked_in_rate=locked_in_rate,
            experience_adjustment=experience_adjustment,
            assumption_changes=assumption_changes,
            services_provided=services_provided,
            coverage_units_current=coverage_units_current,
            coverage_units_remaining=coverage_units_remaining,
            closing_csm=max(Decimal(0), closing_csm),  # CSM cannot be negative
            loss_component=abs(min(Decimal(0), closing_csm)),  # Track if becomes onerous
            meta_data={
                "csm_before_release": float(csm_before_release),
                "release_ratio": float(release_ratio) if coverage_units_remaining > 0 else 1.0,
                "period": reporting_date.isoformat()
            }
        )
        
        db.add(csm_record)
        await db.commit()
        
        return csm_record
    
    async def _get_latest_csm(
        self,
        db: AsyncSession,
        group_id: str,
        before_date: date
    ) -> Optional[CSMModel]:
        """Get the most recent CSM record before a date"""
        
        result = await db.execute(
            select(CSMModel).where(
                and_(
                    CSMModel.contract_group_id == group_id,
                    CSMModel.reporting_date < before_date
                )
            ).order_by(CSMModel.reporting_date.desc())
        )
        
        return result.scalar_one_or_none()
    
    async def _get_locked_in_rate(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Get locked-in discount rate at initial recognition"""
        
        # This would typically come from the yield curve at initial recognition
        # For now, using a simplified approach
        forward_rate = await self.discounting_service.calculate_forward_rate(
            db, 0, 1, valuation_date
        )
        
        return Decimal(str(forward_rate))
    
    async def _calculate_coverage_units(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        valuation_date: date
    ) -> Decimal:
        """Calculate total remaining coverage units"""
        
        # Method depends on coverage_units_method in contract group
        method = contract_group.coverage_units_method
        
        if method == "sum_insured":
            # Use sum insured as coverage units
            from app.models.policy import Policy
            
            result = await db.execute(
                select(Policy).where(
                    and_(
                        Policy.contract_group_id == contract_group.id,
                        Policy.expiry_date > valuation_date
                    )
                )
            )
            policies = result.scalars().all()
            
            total_units = sum(p.sum_insured for p in policies)
            
        elif method == "policy_count":
            # Use number of policies
            from app.models.policy import Policy
            
            result = await db.execute(
                select(Policy).where(
                    and_(
                        Policy.contract_group_id == contract_group.id,
                        Policy.expiry_date > valuation_date
                    )
                )
            )
            policies = result.scalars().all()
            
            total_units = Decimal(len(policies))
            
        else:
            # Premium-based or custom method
            total_units = Decimal(1000)  # Placeholder
        
        return total_units
    
    async def _calculate_current_period_coverage_units(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date
    ) -> Decimal:
        """Calculate coverage units for current period"""
        
        # Simplified: use 1/12 of annual coverage units for monthly reporting
        annual_units = await self._calculate_coverage_units(db, contract_group, reporting_date)
        return annual_units / Decimal(12)
    
    async def _calculate_experience_adjustment(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date,
        new_cashflows: Optional[List[Cashflow]] = None
    ) -> Decimal:
        """Calculate experience adjustment for actual vs expected"""
        
        if not new_cashflows:
            return Decimal(0)
        
        # Compare actual cashflows to expected
        actual_claims = sum(
            cf.amount for cf in new_cashflows 
            if cf.cashflow_type.value == "claim"
        )
        
        # Get expected claims from locked-in assumptions
        expected_claims = Decimal(str(
            contract_group.locked_in_assumptions.get("expected_monthly_claims", 0)
        ))
        
        # Experience adjustment = Expected - Actual (favorable if positive)
        return expected_claims - actual_claims
    
    async def _calculate_assumption_changes(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date
    ) -> Decimal:
        """Calculate impact of assumption changes on CSM"""
        
        # Compare current assumptions to locked-in assumptions
        if not contract_group.current_assumptions:
            return Decimal(0)
        
        locked_in = contract_group.locked_in_assumptions
        current = contract_group.current_assumptions
        
        # Calculate impact of changes
        impact = Decimal(0)
        
        # Discount rate changes (if applicable for VFA)
        if contract_group.ifrs17_model == "VFA":
            old_rate = Decimal(str(locked_in.get("discount_rate", 0.05)))
            new_rate = Decimal(str(current.get("discount_rate", 0.05)))
            rate_impact = (new_rate - old_rate) * Decimal(10000)  # Simplified
            impact += rate_impact
        
        # Expense assumption changes
        old_expense = Decimal(str(locked_in.get("expense_ratio", 0.15)))
        new_expense = Decimal(str(current.get("expense_ratio", 0.15)))
        expense_impact = (old_expense - new_expense) * Decimal(5000)  # Simplified
        impact += expense_impact
        
        return impact
    
    async def _calculate_new_contracts_adjustment(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        new_cashflows: List[Cashflow],
        reporting_date: date
    ) -> Dict:
        """Calculate CSM adjustment for new contracts added to group"""
        
        # Similar to initial recognition but for contracts added mid-period
        pv_result = await self.discounting_service.calculate_present_value(
            db, new_cashflows, reporting_date
        )
        
        premium_cfs = [cf for cf in new_cashflows if cf.cashflow_type.value == "premium"]
        outflow_cfs = [
            cf for cf in new_cashflows 
            if cf.cashflow_type.value in ["claim", "expense"]
        ]
        
        pv_premiums = sum(cf.present_value or cf.amount for cf in premium_cfs)
        pv_outflows = sum(cf.present_value or cf.amount for cf in outflow_cfs)
        
        ra_result = await self.ra_service.calculate_risk_adjustment(
            db, contract_group, outflow_cfs, reporting_date
        )
        
        csm_adjustment = pv_premiums - pv_outflows - ra_result["risk_adjustment"]
        
        return {
            "csm_adjustment": max(Decimal(0), csm_adjustment),
            "loss_recognized": abs(min(Decimal(0), csm_adjustment))
        }