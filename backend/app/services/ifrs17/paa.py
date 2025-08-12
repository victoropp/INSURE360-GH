from typing import Dict, List, Optional
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging

from app.models.contract_group import ContractGroup
from app.models.cashflow import Cashflow, CashflowType
from app.models.policy import Policy

logger = logging.getLogger(__name__)

class PAAService:
    """Premium Allocation Approach service for eligible contracts"""
    
    async def check_paa_eligibility(
        self,
        db: AsyncSession,
        contract_group: ContractGroup
    ) -> Dict:
        """Check if a contract group is eligible for PAA"""
        
        # Get policies in the group
        result = await db.execute(
            select(Policy).where(
                Policy.contract_group_id == contract_group.id
            )
        )
        policies = result.scalars().all()
        
        if not policies:
            return {
                "eligible": False,
                "reason": "No policies in group"
            }
        
        # Check coverage period (must be <= 1 year for automatic eligibility)
        max_coverage_period = max(
            (p.expiry_date - p.inception_date).days / 365.25
            for p in policies
        )
        
        if max_coverage_period <= 1.0:
            return {
                "eligible": True,
                "reason": "Coverage period <= 1 year",
                "max_coverage_period": max_coverage_period
            }
        
        # For longer periods, need to assess if PAA approximates GMM
        # This would require more complex analysis
        # For now, allow PAA for contracts up to 2 years with simple risks
        if max_coverage_period <= 2.0:
            # Check variability of cash flows
            is_low_variability = await self._assess_cash_flow_variability(
                db, contract_group
            )
            
            if is_low_variability:
                return {
                    "eligible": True,
                    "reason": "Low variability in cash flows",
                    "max_coverage_period": max_coverage_period
                }
        
        return {
            "eligible": False,
            "reason": f"Coverage period too long: {max_coverage_period:.1f} years",
            "max_coverage_period": max_coverage_period
        }
    
    async def measure_liability_for_remaining_coverage(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date,
        opening_lrc: Decimal = Decimal(0)
    ) -> Dict:
        """Calculate Liability for Remaining Coverage under PAA"""
        
        # Get cashflows for the period
        result = await db.execute(
            select(Cashflow).where(
                and_(
                    Cashflow.contract_group_id == contract_group.id,
                    Cashflow.cashflow_date <= reporting_date
                )
            )
        )
        cashflows = result.scalars().all()
        
        # Calculate components
        premiums_received = sum(
            cf.amount for cf in cashflows
            if cf.cashflow_type == CashflowType.PREMIUM
        )
        
        acquisition_costs = sum(
            cf.amount for cf in cashflows
            if cf.cashflow_type == CashflowType.ACQUISITION_COST
        )
        
        # Calculate amortization of acquisition costs
        policies = await db.execute(
            select(Policy).where(
                Policy.contract_group_id == contract_group.id
            )
        )
        policies = policies.scalars().all()
        
        if policies:
            total_coverage_period = sum(
                (p.expiry_date - p.inception_date).days 
                for p in policies
            )
            elapsed_period = sum(
                min((reporting_date - p.inception_date).days,
                    (p.expiry_date - p.inception_date).days)
                for p in policies
            )
            
            if total_coverage_period > 0:
                coverage_provided_ratio = elapsed_period / total_coverage_period
            else:
                coverage_provided_ratio = 0
        else:
            coverage_provided_ratio = 0
        
        amortized_acquisition = acquisition_costs * Decimal(str(coverage_provided_ratio))
        
        # Calculate revenue recognized
        revenue_recognized = premiums_received * Decimal(str(coverage_provided_ratio))
        
        # LRC = Opening + Premiums - Revenue - Acquisition Amortization
        lrc = (
            opening_lrc + 
            premiums_received - 
            revenue_recognized - 
            amortized_acquisition
        )
        
        # Check for onerous contracts
        expected_claims = await self._estimate_remaining_claims(
            db, contract_group, reporting_date
        )
        
        if expected_claims > lrc:
            loss_component = expected_claims - lrc
            lrc = expected_claims  # Increase LRC to expected claims
        else:
            loss_component = Decimal(0)
        
        return {
            "lrc": max(Decimal(0), lrc),
            "premiums_received": premiums_received,
            "revenue_recognized": revenue_recognized,
            "acquisition_costs": acquisition_costs,
            "amortized_acquisition": amortized_acquisition,
            "coverage_provided_ratio": coverage_provided_ratio,
            "loss_component": loss_component,
            "expected_remaining_claims": expected_claims
        }
    
    async def measure_liability_for_incurred_claims(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date
    ) -> Dict:
        """Calculate Liability for Incurred Claims under PAA"""
        
        # Get claim cashflows
        result = await db.execute(
            select(Cashflow).where(
                and_(
                    Cashflow.contract_group_id == contract_group.id,
                    Cashflow.cashflow_type == CashflowType.CLAIM,
                    Cashflow.cashflow_date <= reporting_date
                )
            )
        )
        claim_cashflows = result.scalars().all()
        
        # Separate incurred and paid claims
        incurred_claims = sum(
            cf.amount for cf in claim_cashflows
            if cf.source_system == "claims_incurred"
        )
        
        paid_claims = sum(
            cf.amount for cf in claim_cashflows
            if cf.source_system == "claims_paid"
        )
        
        # Get claims handling costs
        result = await db.execute(
            select(Cashflow).where(
                and_(
                    Cashflow.contract_group_id == contract_group.id,
                    Cashflow.cashflow_type == CashflowType.EXPENSE,
                    Cashflow.source_system == "claims_handling",
                    Cashflow.cashflow_date <= reporting_date
                )
            )
        )
        handling_costs = result.scalars().all()
        
        claims_handling_costs = sum(cf.amount for cf in handling_costs)
        
        # Calculate LIC
        lic = incurred_claims - paid_claims + claims_handling_costs
        
        # Add risk adjustment for LIC
        if lic > 0:
            # Simple risk adjustment as percentage
            risk_adjustment = lic * Decimal("0.05")  # 5% risk margin
        else:
            risk_adjustment = Decimal(0)
        
        lic_with_ra = lic + risk_adjustment
        
        return {
            "lic": max(Decimal(0), lic_with_ra),
            "incurred_claims": incurred_claims,
            "paid_claims": paid_claims,
            "claims_handling_costs": claims_handling_costs,
            "outstanding_claims": incurred_claims - paid_claims,
            "risk_adjustment": risk_adjustment
        }
    
    async def calculate_insurance_revenue_paa(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date,
        lrc_movement: Dict
    ) -> Dict:
        """Calculate insurance revenue under PAA"""
        
        # Revenue = Premiums allocated to period + Amortized acquisition costs
        revenue = (
            lrc_movement["revenue_recognized"] + 
            lrc_movement["amortized_acquisition"]
        )
        
        # Adjust for loss component if any
        if lrc_movement["loss_component"] > 0:
            # Reduce revenue by loss component changes
            revenue -= lrc_movement["loss_component"]
        
        return {
            "insurance_revenue": max(Decimal(0), revenue),
            "premium_allocation": lrc_movement["revenue_recognized"],
            "acquisition_amortization": lrc_movement["amortized_acquisition"],
            "loss_component_adjustment": -lrc_movement["loss_component"]
        }
    
    async def calculate_insurance_service_expense_paa(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date,
        lic_movement: Dict
    ) -> Dict:
        """Calculate insurance service expense under PAA"""
        
        # Service expense = Incurred claims + Claims handling costs
        service_expense = (
            lic_movement["incurred_claims"] + 
            lic_movement["claims_handling_costs"]
        )
        
        # Add any loss component recognized
        from_loss_component = Decimal(0)  # Would come from LRC calculation
        
        return {
            "insurance_service_expense": service_expense + from_loss_component,
            "incurred_claims": lic_movement["incurred_claims"],
            "claims_handling_costs": lic_movement["claims_handling_costs"],
            "loss_component_expense": from_loss_component
        }
    
    async def _assess_cash_flow_variability(
        self,
        db: AsyncSession,
        contract_group: ContractGroup
    ) -> bool:
        """Assess if cash flows have low variability"""
        
        # Get expected cashflows
        result = await db.execute(
            select(Cashflow).where(
                Cashflow.contract_group_id == contract_group.id
            )
        )
        cashflows = result.scalars().all()
        
        if not cashflows:
            return True  # No cashflows = low variability
        
        # Calculate coefficient of variation for claims
        claim_amounts = [
            float(cf.amount) for cf in cashflows
            if cf.cashflow_type == CashflowType.CLAIM
        ]
        
        if not claim_amounts:
            return True
        
        import numpy as np
        mean_claims = np.mean(claim_amounts)
        std_claims = np.std(claim_amounts)
        
        if mean_claims == 0:
            return True
        
        cv = std_claims / mean_claims
        
        # Low variability if CV < 0.3 (30%)
        return cv < 0.3
    
    async def _estimate_remaining_claims(
        self,
        db: AsyncSession,
        contract_group: ContractGroup,
        reporting_date: date
    ) -> Decimal:
        """Estimate remaining claims for onerous test"""
        
        # Get future expected claims
        result = await db.execute(
            select(Cashflow).where(
                and_(
                    Cashflow.contract_group_id == contract_group.id,
                    Cashflow.cashflow_type == CashflowType.CLAIM,
                    Cashflow.cashflow_date > reporting_date
                )
            )
        )
        future_claims = result.scalars().all()
        
        total_expected = sum(cf.amount for cf in future_claims)
        
        # Add margin for uncertainty
        margin = total_expected * Decimal("0.1")  # 10% margin
        
        return total_expected + margin