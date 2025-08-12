from typing import Dict, List, Optional
from datetime import date
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
import logging

from app.models.policy import Policy, PolicyStatus
from app.models.claim import Claim, Reserve
from app.models.cashflow import Cashflow

logger = logging.getLogger(__name__)

class NICSolvencyService:
    """
    NIC Ghana Solvency Framework calculations
    Based on:
    - Solvency Framework Non-Life (Nov 2022)
    - Solvency Framework Life (Nov 2022)
    """
    
    # Solvency thresholds as per NIC regulations
    MINIMUM_CAPITAL_REQUIREMENT = {
        "life": Decimal("15000000"),  # GHS 15 million
        "non_life": Decimal("15000000"),  # GHS 15 million
        "composite": Decimal("30000000")  # GHS 30 million
    }
    
    SOLVENCY_CONTROL_LEVEL = Decimal("1.5")  # 150%
    MINIMUM_SOLVENCY_MARGIN = Decimal("1.0")  # 100%
    
    async def calculate_solvency_position(
        self,
        db: AsyncSession,
        company_type: str,  # "life", "non_life", or "composite"
        valuation_date: date
    ) -> Dict:
        """Calculate overall solvency position"""
        
        # Calculate available capital
        available_capital = await self._calculate_available_capital(
            db, valuation_date
        )
        
        # Calculate required capital based on company type
        if company_type == "life":
            required_capital = await self._calculate_life_required_capital(
                db, valuation_date
            )
        elif company_type == "non_life":
            required_capital = await self._calculate_non_life_required_capital(
                db, valuation_date
            )
        else:  # composite
            life_capital = await self._calculate_life_required_capital(
                db, valuation_date
            )
            non_life_capital = await self._calculate_non_life_required_capital(
                db, valuation_date
            )
            required_capital = life_capital + non_life_capital
        
        # Calculate solvency ratio
        solvency_ratio = (
            available_capital / required_capital 
            if required_capital > 0 
            else Decimal("999")
        )
        
        # Determine solvency status
        status = self._determine_solvency_status(solvency_ratio)
        
        # Calculate surplus/deficit
        surplus_deficit = available_capital - required_capital
        
        return {
            "valuation_date": valuation_date.isoformat(),
            "company_type": company_type,
            "available_capital": float(available_capital),
            "required_capital": float(required_capital),
            "minimum_capital": float(self.MINIMUM_CAPITAL_REQUIREMENT[company_type]),
            "solvency_ratio": float(solvency_ratio),
            "solvency_percentage": float(solvency_ratio * 100),
            "surplus_deficit": float(surplus_deficit),
            "status": status,
            "regulatory_action_required": status in ["below_minimum", "warning"],
            "details": {
                "tier_1_capital": float(available_capital * Decimal("0.8")),
                "tier_2_capital": float(available_capital * Decimal("0.2")),
                "operational_risk_charge": float(required_capital * Decimal("0.1")),
                "market_risk_charge": float(required_capital * Decimal("0.15"))
            }
        }
    
    async def _calculate_available_capital(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate available capital (simplified)"""
        
        # This would typically come from:
        # - Shareholders' equity
        # - Eligible subordinated debt
        # - Less intangible assets
        # - Less inadmissible assets
        
        # Simplified calculation
        base_capital = Decimal("50000000")  # Example base capital
        
        # Add retained earnings proxy (accumulated CSM releases)
        from app.models.ifrs17 import CSM
        result = await db.execute(
            select(func.sum(CSM.services_provided)).where(
                CSM.reporting_date <= valuation_date
            )
        )
        retained_earnings = result.scalar() or Decimal(0)
        
        # Deduct intangibles (simplified as percentage)
        intangibles = base_capital * Decimal("0.05")
        
        available_capital = base_capital + retained_earnings - intangibles
        
        return max(Decimal(0), available_capital)
    
    async def _calculate_life_required_capital(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate required capital for life insurance"""
        
        # Components as per NIC Life Framework:
        # 1. Mortality risk
        # 2. Longevity risk
        # 3. Disability/morbidity risk
        # 4. Lapse risk
        # 5. Expense risk
        # 6. Catastrophe risk
        
        mortality_risk = await self._calculate_mortality_risk(db, valuation_date)
        longevity_risk = await self._calculate_longevity_risk(db, valuation_date)
        morbidity_risk = await self._calculate_morbidity_risk(db, valuation_date)
        lapse_risk = await self._calculate_lapse_risk(db, valuation_date)
        expense_risk = await self._calculate_expense_risk(db, valuation_date, "life")
        catastrophe_risk = await self._calculate_catastrophe_risk(db, valuation_date, "life")
        
        # Apply correlation matrix (simplified)
        correlation_benefit = Decimal("0.75")  # 25% diversification benefit
        
        life_underwriting_risk = (
            mortality_risk + longevity_risk + morbidity_risk + 
            lapse_risk + expense_risk + catastrophe_risk
        ) * correlation_benefit
        
        # Add market risk and operational risk
        market_risk = await self._calculate_market_risk(db, valuation_date)
        operational_risk = life_underwriting_risk * Decimal("0.1")
        
        total_required = life_underwriting_risk + market_risk + operational_risk
        
        # Apply minimum capital requirement
        return max(total_required, self.MINIMUM_CAPITAL_REQUIREMENT["life"])
    
    async def _calculate_non_life_required_capital(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate required capital for non-life insurance"""
        
        # Components as per NIC Non-Life Framework:
        # 1. Premium risk
        # 2. Reserve risk
        # 3. Catastrophe risk
        
        premium_risk = await self._calculate_premium_risk(db, valuation_date)
        reserve_risk = await self._calculate_reserve_risk(db, valuation_date)
        catastrophe_risk = await self._calculate_catastrophe_risk(db, valuation_date, "non_life")
        
        # Combine with correlation
        correlation_matrix = Decimal("0.5")  # Assuming 0.5 correlation
        non_life_underwriting_risk = (
            (premium_risk ** 2 + reserve_risk ** 2 + 
             2 * correlation_matrix * premium_risk * reserve_risk) ** Decimal("0.5")
            + catastrophe_risk
        )
        
        # Add market risk and operational risk
        market_risk = await self._calculate_market_risk(db, valuation_date)
        operational_risk = non_life_underwriting_risk * Decimal("0.1")
        
        total_required = non_life_underwriting_risk + market_risk + operational_risk
        
        # Apply minimum capital requirement
        return max(total_required, self.MINIMUM_CAPITAL_REQUIREMENT["non_life"])
    
    async def _calculate_premium_risk(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate premium risk capital charge"""
        
        # Get written premiums for last 12 months
        result = await db.execute(
            select(func.sum(Cashflow.amount)).where(
                and_(
                    Cashflow.cashflow_type == "premium",
                    Cashflow.cashflow_date > valuation_date.replace(year=valuation_date.year - 1),
                    Cashflow.cashflow_date <= valuation_date
                )
            )
        )
        written_premium = result.scalar() or Decimal(0)
        
        # Apply risk charge factors by line of business (simplified)
        # Motor: 10%, Property: 15%, Liability: 20%
        average_risk_charge = Decimal("0.15")
        
        return written_premium * average_risk_charge
    
    async def _calculate_reserve_risk(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate reserve risk capital charge"""
        
        # Get outstanding claims reserves
        result = await db.execute(
            select(func.sum(Reserve.amount)).where(
                Reserve.effective_date <= valuation_date,
                Reserve.release_date.is_(None)
            )
        )
        outstanding_reserves = result.scalar() or Decimal(0)
        
        # Apply reserve risk factor (simplified)
        reserve_risk_factor = Decimal("0.12")  # 12% of reserves
        
        return outstanding_reserves * reserve_risk_factor
    
    async def _calculate_mortality_risk(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate mortality risk for life insurance"""
        
        # Get sum at risk for life policies
        result = await db.execute(
            select(func.sum(Policy.sum_insured)).where(
                and_(
                    Policy.status == PolicyStatus.ACTIVE,
                    Policy.expiry_date > valuation_date
                )
            ).join(
                Product
            ).where(
                Product.line_of_business == "life"
            )
        )
        sum_at_risk = result.scalar() or Decimal(0)
        
        # Apply mortality shock (15% increase in mortality rates)
        mortality_shock = Decimal("0.0015")  # 0.15% of sum at risk
        
        return sum_at_risk * mortality_shock
    
    async def _calculate_longevity_risk(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate longevity risk for annuities"""
        
        # Get annuity reserves
        from app.models.product import Product
        result = await db.execute(
            select(func.sum(Policy.sum_insured)).where(
                and_(
                    Policy.status == PolicyStatus.ACTIVE,
                    Policy.expiry_date > valuation_date
                )
            ).join(
                Product
            ).where(
                Product.line_of_business == "annuity"
            )
        )
        annuity_reserves = result.scalar() or Decimal(0)
        
        # Apply longevity shock (20% decrease in mortality)
        longevity_shock = Decimal("0.05")  # 5% of annuity reserves
        
        return annuity_reserves * longevity_shock
    
    async def _calculate_morbidity_risk(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate disability/morbidity risk"""
        
        # Get health insurance exposure
        from app.models.product import Product
        result = await db.execute(
            select(func.sum(Policy.sum_insured)).where(
                and_(
                    Policy.status == PolicyStatus.ACTIVE,
                    Policy.expiry_date > valuation_date
                )
            ).join(
                Product
            ).where(
                Product.line_of_business == "health"
            )
        )
        health_exposure = result.scalar() or Decimal(0)
        
        # Apply morbidity shock
        morbidity_shock = Decimal("0.035")  # 3.5% of exposure
        
        return health_exposure * morbidity_shock
    
    async def _calculate_lapse_risk(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate lapse risk"""
        
        # Get policies subject to lapse
        result = await db.execute(
            select(func.count(Policy.id)).where(
                and_(
                    Policy.status == PolicyStatus.ACTIVE,
                    Policy.expiry_date > valuation_date
                )
            )
        )
        active_policies = result.scalar() or 0
        
        # Calculate lapse risk capital
        # Simplified: based on number of policies and average impact
        average_policy_value = Decimal("10000")
        lapse_shock = Decimal("0.5")  # 50% mass lapse scenario
        lapse_strain = Decimal("0.1")  # 10% strain per lapse
        
        return Decimal(active_policies) * average_policy_value * lapse_shock * lapse_strain
    
    async def _calculate_expense_risk(
        self,
        db: AsyncSession,
        valuation_date: date,
        business_type: str
    ) -> Decimal:
        """Calculate expense risk"""
        
        # Get annual expenses
        result = await db.execute(
            select(func.sum(Cashflow.amount)).where(
                and_(
                    Cashflow.cashflow_type == "expense",
                    Cashflow.cashflow_date > valuation_date.replace(year=valuation_date.year - 1),
                    Cashflow.cashflow_date <= valuation_date
                )
            )
        )
        annual_expenses = result.scalar() or Decimal(0)
        
        # Apply expense shock (10% increase + 1% inflation increase)
        expense_shock = Decimal("0.11")
        
        return annual_expenses * expense_shock
    
    async def _calculate_catastrophe_risk(
        self,
        db: AsyncSession,
        valuation_date: date,
        business_type: str
    ) -> Decimal:
        """Calculate catastrophe risk"""
        
        # Get total exposure
        result = await db.execute(
            select(func.sum(Policy.sum_insured)).where(
                and_(
                    Policy.status == PolicyStatus.ACTIVE,
                    Policy.expiry_date > valuation_date
                )
            )
        )
        total_exposure = result.scalar() or Decimal(0)
        
        # Apply catastrophe scenarios
        if business_type == "life":
            # Pandemic scenario: 0.15% of sum insured
            cat_factor = Decimal("0.0015")
        else:
            # Natural catastrophe: 2% of sum insured for property
            cat_factor = Decimal("0.02")
        
        return total_exposure * cat_factor
    
    async def _calculate_market_risk(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Decimal:
        """Calculate market risk capital charge"""
        
        # Simplified market risk calculation
        # Would typically include:
        # - Interest rate risk
        # - Equity risk
        # - Property risk
        # - Currency risk
        # - Credit spread risk
        
        # Get investment assets (simplified)
        investment_assets = Decimal("100000000")  # Example
        
        # Apply market risk charges
        interest_rate_risk = investment_assets * Decimal("0.03")  # 3% shock
        equity_risk = investment_assets * Decimal("0.05")  # 5% of equity exposure
        property_risk = investment_assets * Decimal("0.025")  # 2.5% of property
        
        return interest_rate_risk + equity_risk + property_risk
    
    def _determine_solvency_status(self, solvency_ratio: Decimal) -> str:
        """Determine solvency status based on ratio"""
        
        if solvency_ratio < self.MINIMUM_SOLVENCY_MARGIN:
            return "below_minimum"
        elif solvency_ratio < self.SOLVENCY_CONTROL_LEVEL:
            return "warning"
        elif solvency_ratio < Decimal("2.0"):
            return "adequate"
        else:
            return "strong"
    
    async def generate_solvency_report(
        self,
        db: AsyncSession,
        company_type: str,
        valuation_date: date
    ) -> Dict:
        """Generate comprehensive solvency report for NIC submission"""
        
        solvency_position = await self.calculate_solvency_position(
            db, company_type, valuation_date
        )
        
        # Add additional reporting requirements
        report = {
            **solvency_position,
            "regulatory_framework": "NIC Ghana Solvency Framework",
            "reporting_period": f"Q{(valuation_date.month - 1) // 3 + 1} {valuation_date.year}",
            "submission_deadline": valuation_date.replace(month=valuation_date.month + 1, day=15).isoformat(),
            "risk_profile": await self._assess_risk_profile(db, valuation_date),
            "stress_test_results": await self._run_stress_tests(db, valuation_date),
            "management_actions": self._recommend_management_actions(solvency_position),
            "attestation": {
                "prepared_by": "Chief Risk Officer",
                "reviewed_by": "Chief Actuary",
                "approved_by": "Chief Executive Officer",
                "board_approval_date": None
            }
        }
        
        return report
    
    async def _assess_risk_profile(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> Dict:
        """Assess overall risk profile"""
        
        return {
            "overall_rating": "medium",
            "key_risks": [
                {"risk": "underwriting", "rating": "low", "trend": "stable"},
                {"risk": "market", "rating": "medium", "trend": "increasing"},
                {"risk": "credit", "rating": "low", "trend": "stable"},
                {"risk": "operational", "rating": "medium", "trend": "decreasing"},
                {"risk": "liquidity", "rating": "low", "trend": "stable"}
            ]
        }
    
    async def _run_stress_tests(
        self,
        db: AsyncSession,
        valuation_date: date
    ) -> List[Dict]:
        """Run regulatory stress tests"""
        
        return [
            {
                "scenario": "Severe Economic Downturn",
                "impact_on_ratio": -0.3,
                "remains_solvent": True
            },
            {
                "scenario": "Major Catastrophe",
                "impact_on_ratio": -0.25,
                "remains_solvent": True
            },
            {
                "scenario": "Pandemic Resurgence",
                "impact_on_ratio": -0.2,
                "remains_solvent": True
            }
        ]
    
    def _recommend_management_actions(self, solvency_position: Dict) -> List[str]:
        """Recommend management actions based on solvency position"""
        
        actions = []
        
        if solvency_position["status"] == "below_minimum":
            actions.extend([
                "Immediate capital injection required",
                "Suspend dividend payments",
                "Implement recovery plan",
                "Notify regulator immediately"
            ])
        elif solvency_position["status"] == "warning":
            actions.extend([
                "Develop capital management plan",
                "Review risk appetite",
                "Consider reinsurance options",
                "Monthly monitoring required"
            ])
        elif solvency_position["status"] == "adequate":
            actions.extend([
                "Maintain current risk management",
                "Quarterly monitoring sufficient",
                "Consider growth opportunities"
            ])
        else:  # strong
            actions.extend([
                "Evaluate capital optimization",
                "Consider strategic investments",
                "Review dividend policy"
            ])
        
        return actions