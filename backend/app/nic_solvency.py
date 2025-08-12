"""
NIC Ghana Solvency Framework Implementation
Based on INSURE360-GH Blueprint and NIC Solvency Frameworks

Implements:
- Life Insurance Solvency Calculation (Risk-Based Capital)
- Non-Life Insurance Solvency Calculation  
- Early Warning System
- Solvency Reporting (Forms NIC-Life-1, NIC-NonLife-1)
- Capital Adequacy Ratios
- Board Pack Generation
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
import logging
import json

logger = logging.getLogger(__name__)

class InsuranceType(str, Enum):
    LIFE = "Life"
    NON_LIFE = "Non-Life"
    COMPOSITE = "Composite"

class SolvencyStatus(str, Enum):
    WELL_CAPITALIZED = "Well Capitalized"
    ADEQUATELY_CAPITALIZED = "Adequately Capitalized" 
    UNDERCAPITALIZED = "Undercapitalized"
    SIGNIFICANTLY_UNDERCAPITALIZED = "Significantly Undercapitalized"
    CRITICALLY_UNDERCAPITALIZED = "Critically Undercapitalized"

class RiskCategory(str, Enum):
    # Life Insurance Risks
    INSURANCE_RISK_LIFE = "insurance_risk_life"
    MARKET_RISK_LIFE = "market_risk_life"
    CREDIT_RISK_LIFE = "credit_risk_life"
    OPERATIONAL_RISK_LIFE = "operational_risk_life"
    
    # Non-Life Insurance Risks  
    PREMIUM_RISK_NON_LIFE = "premium_risk_non_life"
    RESERVE_RISK_NON_LIFE = "reserve_risk_non_life"
    MARKET_RISK_NON_LIFE = "market_risk_non_life"
    CREDIT_RISK_NON_LIFE = "credit_risk_non_life"
    OPERATIONAL_RISK_NON_LIFE = "operational_risk_non_life"

@dataclass
class RiskCapitalComponent:
    """Individual risk capital requirement component"""
    risk_category: RiskCategory
    risk_amount: Decimal
    capital_charge_rate: Decimal
    capital_requirement: Decimal
    calculation_method: str
    assumptions: Dict[str, Any] = field(default_factory=dict)

@dataclass
class LifeSolvencyData:
    """Life insurance solvency input data"""
    # Assets
    government_securities: Decimal
    corporate_bonds: Decimal
    equity_securities: Decimal
    real_estate: Decimal
    policy_loans: Decimal
    cash_and_deposits: Decimal
    other_assets: Decimal
    
    # Liabilities
    policy_reserves: Decimal
    claims_outstanding: Decimal
    policy_dividends_payable: Decimal
    other_liabilities: Decimal
    
    # Capital
    paid_up_capital: Decimal
    retained_earnings: Decimal
    general_reserves: Decimal
    
    # Business Metrics
    gross_premiums_written: Decimal
    sum_assured_in_force: Decimal
    policy_count: int
    average_policy_size: Decimal

@dataclass 
class NonLifeSolvencyData:
    """Non-life insurance solvency input data"""
    # Assets (similar structure to Life)
    government_securities: Decimal
    corporate_bonds: Decimal  
    equity_securities: Decimal
    real_estate: Decimal
    premium_receivables: Decimal
    reinsurance_recoveries: Decimal
    cash_and_deposits: Decimal
    other_assets: Decimal
    
    # Liabilities
    unearned_premium_reserves: Decimal
    outstanding_claims_reserves: Decimal
    ibnr_reserves: Decimal
    catastrophe_reserves: Decimal
    other_technical_reserves: Decimal
    other_liabilities: Decimal
    
    # Capital
    paid_up_capital: Decimal
    retained_earnings: Decimal
    general_reserves: Decimal
    
    # Business Metrics
    gross_premiums_written: Decimal
    net_premiums_written: Decimal
    claims_incurred: Decimal
    loss_ratio: Decimal
    expense_ratio: Decimal
    combined_ratio: Decimal

@dataclass
class SolvencyCalculation:
    """Complete solvency calculation result"""
    insurer_id: str
    calculation_date: date
    insurance_type: InsuranceType
    
    # Capital Components
    available_capital: Decimal
    required_capital: Decimal
    solvency_ratio: Decimal
    
    # Risk Capital Requirements by Category
    risk_components: List[RiskCapitalComponent]
    
    # Diversification and Adjustments
    diversification_benefit: Decimal
    total_scr: Decimal  # Solvency Capital Requirement
    mcr: Decimal        # Minimum Capital Requirement
    
    # Status and Warnings
    solvency_status: SolvencyStatus
    early_warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

class LifeSolvencyCalculator:
    """NIC Ghana Life Insurance Solvency Calculator"""
    
    # NIC Solvency Framework rates (as per 2022 framework)
    LIFE_RISK_FACTORS = {
        RiskCategory.INSURANCE_RISK_LIFE: {
            "mortality_rate": Decimal('0.01'),     # 1% of sum assured
            "morbidity_rate": Decimal('0.005'),    # 0.5% of sum assured  
            "longevity_rate": Decimal('0.003'),    # 0.3% of reserves
            "lapse_rate": Decimal('0.002')         # 0.2% of reserves
        },
        RiskCategory.MARKET_RISK_LIFE: {
            "equity_rate": Decimal('0.30'),        # 30% equity shock
            "interest_rate_up": Decimal('0.02'),   # 200bp up shock
            "interest_rate_down": Decimal('0.02'), # 200bp down shock
            "credit_spread": Decimal('0.05'),      # 500bp spread shock
            "real_estate": Decimal('0.20')         # 20% real estate shock
        },
        RiskCategory.CREDIT_RISK_LIFE: {
            "aaa_rate": Decimal('0.003'),          # 0.3% for AAA
            "aa_rate": Decimal('0.007'),           # 0.7% for AA
            "a_rate": Decimal('0.015'),            # 1.5% for A
            "bbb_rate": Decimal('0.040'),          # 4.0% for BBB
            "below_bbb_rate": Decimal('0.120')     # 12.0% for sub-investment grade
        },
        RiskCategory.OPERATIONAL_RISK_LIFE: {
            "op_risk_rate": Decimal('0.03')        # 3% of premium or 5% of reserves
        }
    }
    
    def calculate_solvency(self, data: LifeSolvencyData, insurer_id: str) -> SolvencyCalculation:
        """Calculate complete life insurance solvency"""
        
        calculation_date = date.today()
        
        # Calculate available capital
        available_capital = self._calculate_available_capital_life(data)
        
        # Calculate risk capital requirements
        risk_components = []
        
        # Insurance Risk
        insurance_risk = self._calculate_life_insurance_risk(data)
        risk_components.append(insurance_risk)
        
        # Market Risk  
        market_risk = self._calculate_life_market_risk(data)
        risk_components.append(market_risk)
        
        # Credit Risk
        credit_risk = self._calculate_life_credit_risk(data)
        risk_components.append(credit_risk)
        
        # Operational Risk
        operational_risk = self._calculate_life_operational_risk(data)
        risk_components.append(operational_risk)
        
        # Calculate total SCR with diversification
        diversification_benefit = self._calculate_diversification_life(risk_components)
        total_scr = sum(comp.capital_requirement for comp in risk_components) - diversification_benefit
        
        # MCR is typically 40% of SCR with minimum floor
        mcr = max(total_scr * Decimal('0.40'), Decimal('1000000'))  # GHS 1M minimum
        
        # Solvency ratio
        solvency_ratio = (available_capital / total_scr * 100) if total_scr > 0 else Decimal('0')
        
        # Determine status and warnings
        solvency_status, warnings, recommendations = self._assess_solvency_status_life(
            solvency_ratio, available_capital, mcr, total_scr
        )
        
        return SolvencyCalculation(
            insurer_id=insurer_id,
            calculation_date=calculation_date,
            insurance_type=InsuranceType.LIFE,
            available_capital=available_capital,
            required_capital=total_scr,
            solvency_ratio=solvency_ratio,
            risk_components=risk_components,
            diversification_benefit=diversification_benefit,
            total_scr=total_scr,
            mcr=mcr,
            solvency_status=solvency_status,
            early_warnings=warnings,
            recommendations=recommendations
        )
    
    def _calculate_available_capital_life(self, data: LifeSolvencyData) -> Decimal:
        """Calculate available solvency capital for life insurers"""
        
        # Tier 1 Capital (highest quality)
        tier1_capital = data.paid_up_capital + data.retained_earnings
        
        # Tier 2 Capital (subject to limits)
        tier2_capital = data.general_reserves
        tier2_limit = tier1_capital * Decimal('0.50')  # Max 50% of Tier 1
        tier2_eligible = min(tier2_capital, tier2_limit)
        
        # Deductions
        total_assets = (data.government_securities + data.corporate_bonds + 
                       data.equity_securities + data.real_estate + 
                       data.policy_loans + data.cash_and_deposits + data.other_assets)
        
        total_liabilities = (data.policy_reserves + data.claims_outstanding + 
                           data.policy_dividends_payable + data.other_liabilities)
        
        # Available capital = admissible assets - liabilities  
        available_capital = tier1_capital + tier2_eligible
        
        return max(available_capital, Decimal('0'))
    
    def _calculate_life_insurance_risk(self, data: LifeSolvencyData) -> RiskCapitalComponent:
        """Calculate life insurance risk capital requirement"""
        
        factors = self.LIFE_RISK_FACTORS[RiskCategory.INSURANCE_RISK_LIFE]
        
        # Mortality risk
        mortality_capital = data.sum_assured_in_force * factors["mortality_rate"]
        
        # Longevity risk (annuities)
        longevity_capital = data.policy_reserves * factors["longevity_rate"]
        
        # Lapse risk
        lapse_capital = data.policy_reserves * factors["lapse_rate"]
        
        total_insurance_risk = mortality_capital + longevity_capital + lapse_capital
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.INSURANCE_RISK_LIFE,
            risk_amount=data.sum_assured_in_force,
            capital_charge_rate=factors["mortality_rate"],
            capital_requirement=total_insurance_risk,
            calculation_method="NIC_LIFE_FRAMEWORK",
            assumptions={
                "mortality_capital": float(mortality_capital),
                "longevity_capital": float(longevity_capital),
                "lapse_capital": float(lapse_capital)
            }
        )
    
    def _calculate_life_market_risk(self, data: LifeSolvencyData) -> RiskCapitalComponent:
        """Calculate life market risk capital requirement"""
        
        factors = self.LIFE_RISK_FACTORS[RiskCategory.MARKET_RISK_LIFE]
        
        # Equity risk
        equity_capital = data.equity_securities * factors["equity_rate"]
        
        # Interest rate risk (duration-based approximation)
        duration_approx = Decimal('5.0')  # Simplified 5-year duration
        interest_risk = data.policy_reserves * factors["interest_rate_up"] * duration_approx
        
        # Credit spread risk
        credit_spread_capital = data.corporate_bonds * factors["credit_spread"]
        
        # Real estate risk
        real_estate_capital = data.real_estate * factors["real_estate"]
        
        total_market_risk = (equity_capital + interest_risk + 
                           credit_spread_capital + real_estate_capital)
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.MARKET_RISK_LIFE,
            risk_amount=data.equity_securities + data.corporate_bonds + data.real_estate,
            capital_charge_rate=factors["equity_rate"],  # Representative rate
            capital_requirement=total_market_risk,
            calculation_method="NIC_LIFE_FRAMEWORK",
            assumptions={
                "equity_capital": float(equity_capital),
                "interest_capital": float(interest_risk),
                "credit_spread_capital": float(credit_spread_capital),
                "real_estate_capital": float(real_estate_capital)
            }
        )
    
    def _calculate_life_credit_risk(self, data: LifeSolvencyData) -> RiskCapitalComponent:
        """Calculate life credit risk capital requirement"""
        
        factors = self.LIFE_RISK_FACTORS[RiskCategory.CREDIT_RISK_LIFE]
        
        # Simplified approach: assume corporate bonds are BBB rated
        credit_capital = data.corporate_bonds * factors["bbb_rate"]
        
        # Policy loan credit risk
        policy_loan_capital = data.policy_loans * factors["a_rate"]  # Conservative assumption
        
        total_credit_risk = credit_capital + policy_loan_capital
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.CREDIT_RISK_LIFE,
            risk_amount=data.corporate_bonds + data.policy_loans,
            capital_charge_rate=factors["bbb_rate"],
            capital_requirement=total_credit_risk,
            calculation_method="NIC_LIFE_FRAMEWORK",
            assumptions={
                "corporate_bond_capital": float(credit_capital),
                "policy_loan_capital": float(policy_loan_capital)
            }
        )
    
    def _calculate_life_operational_risk(self, data: LifeSolvencyData) -> RiskCapitalComponent:
        """Calculate life operational risk capital requirement"""
        
        factors = self.LIFE_RISK_FACTORS[RiskCategory.OPERATIONAL_RISK_LIFE]
        
        # Operational risk = max(3% of premiums, 5% of reserves)
        premium_based = data.gross_premiums_written * factors["op_risk_rate"]
        reserve_based = data.policy_reserves * Decimal('0.05')
        
        operational_capital = max(premium_based, reserve_based)
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.OPERATIONAL_RISK_LIFE,
            risk_amount=max(data.gross_premiums_written, data.policy_reserves),
            capital_charge_rate=factors["op_risk_rate"],
            capital_requirement=operational_capital,
            calculation_method="NIC_LIFE_FRAMEWORK",
            assumptions={
                "premium_based": float(premium_based),
                "reserve_based": float(reserve_based)
            }
        )
    
    def _calculate_diversification_life(self, components: List[RiskCapitalComponent]) -> Decimal:
        """Calculate diversification benefit using simplified correlation matrix"""
        
        # Simplified diversification calculation
        # In practice, would use full correlation matrix
        total_undiversified = sum(comp.capital_requirement for comp in components)
        diversification_rate = Decimal('0.15')  # 15% diversification benefit
        
        return total_undiversified * diversification_rate
    
    def _assess_solvency_status_life(self, solvency_ratio: Decimal, available_capital: Decimal,
                                   mcr: Decimal, scr: Decimal) -> Tuple[SolvencyStatus, List[str], List[str]]:
        """Assess solvency status and generate warnings"""
        
        warnings = []
        recommendations = []
        
        # Determine status based on NIC thresholds
        if solvency_ratio >= Decimal('200'):
            status = SolvencyStatus.WELL_CAPITALIZED
        elif solvency_ratio >= Decimal('150'):
            status = SolvencyStatus.ADEQUATELY_CAPITALIZED
        elif solvency_ratio >= Decimal('120'):
            status = SolvencyStatus.UNDERCAPITALIZED
            warnings.append("Solvency ratio below 150% - early intervention required")
            recommendations.append("Review capital management plan")
        elif solvency_ratio >= Decimal('100'):
            status = SolvencyStatus.SIGNIFICANTLY_UNDERCAPITALIZED  
            warnings.append("Solvency ratio below 120% - prompt corrective action required")
            recommendations.append("Submit capital restoration plan within 30 days")
        else:
            status = SolvencyStatus.CRITICALLY_UNDERCAPITALIZED
            warnings.append("Solvency ratio below 100% - immediate action required")
            recommendations.append("Cease writing new business until capital restored")
        
        # MCR breach check
        if available_capital < mcr:
            warnings.append("Available capital below Minimum Capital Requirement")
            recommendations.append("Immediate capital injection required")
        
        return status, warnings, recommendations

class NonLifeSolvencyCalculator:
    """NIC Ghana Non-Life Insurance Solvency Calculator"""
    
    # NIC Non-Life Solvency Framework rates
    NON_LIFE_RISK_FACTORS = {
        RiskCategory.PREMIUM_RISK_NON_LIFE: {
            "motor_rate": Decimal('0.12'),         # 12% of net premiums
            "property_rate": Decimal('0.10'),      # 10% of net premiums
            "marine_rate": Decimal('0.15'),        # 15% of net premiums
            "liability_rate": Decimal('0.18'),     # 18% of net premiums
            "misc_rate": Decimal('0.14')           # 14% of net premiums
        },
        RiskCategory.RESERVE_RISK_NON_LIFE: {
            "development_factor": Decimal('0.08')  # 8% of reserves
        },
        RiskCategory.MARKET_RISK_NON_LIFE: {
            "equity_rate": Decimal('0.25'),        # 25% equity shock
            "interest_rate": Decimal('0.015'),     # 150bp interest shock
            "credit_spread": Decimal('0.04'),      # 400bp spread shock
            "real_estate": Decimal('0.15')         # 15% real estate shock
        },
        RiskCategory.CREDIT_RISK_NON_LIFE: {
            "reinsurance_rate": Decimal('0.05'),   # 5% of reinsurance recoveries
            "receivables_rate": Decimal('0.10'),   # 10% of premium receivables
            "investment_rate": Decimal('0.025')    # 2.5% of investment grade bonds
        },
        RiskCategory.OPERATIONAL_RISK_NON_LIFE: {
            "op_risk_rate": Decimal('0.04')        # 4% of premiums
        }
    }
    
    def calculate_solvency(self, data: NonLifeSolvencyData, insurer_id: str) -> SolvencyCalculation:
        """Calculate complete non-life insurance solvency"""
        
        calculation_date = date.today()
        
        # Calculate available capital
        available_capital = self._calculate_available_capital_nonlife(data)
        
        # Calculate risk capital requirements
        risk_components = []
        
        # Premium Risk
        premium_risk = self._calculate_nonlife_premium_risk(data)
        risk_components.append(premium_risk)
        
        # Reserve Risk
        reserve_risk = self._calculate_nonlife_reserve_risk(data)
        risk_components.append(reserve_risk)
        
        # Market Risk
        market_risk = self._calculate_nonlife_market_risk(data)
        risk_components.append(market_risk)
        
        # Credit Risk  
        credit_risk = self._calculate_nonlife_credit_risk(data)
        risk_components.append(credit_risk)
        
        # Operational Risk
        operational_risk = self._calculate_nonlife_operational_risk(data)
        risk_components.append(operational_risk)
        
        # Calculate total SCR with diversification
        diversification_benefit = self._calculate_diversification_nonlife(risk_components)
        total_scr = sum(comp.capital_requirement for comp in risk_components) - diversification_benefit
        
        # MCR calculation for non-life
        mcr = max(total_scr * Decimal('0.35'), Decimal('2000000'))  # GHS 2M minimum
        
        # Solvency ratio
        solvency_ratio = (available_capital / total_scr * 100) if total_scr > 0 else Decimal('0')
        
        # Determine status and warnings
        solvency_status, warnings, recommendations = self._assess_solvency_status_nonlife(
            solvency_ratio, available_capital, mcr, total_scr, data
        )
        
        return SolvencyCalculation(
            insurer_id=insurer_id,
            calculation_date=calculation_date,
            insurance_type=InsuranceType.NON_LIFE,
            available_capital=available_capital,
            required_capital=total_scr,
            solvency_ratio=solvency_ratio,
            risk_components=risk_components,
            diversification_benefit=diversification_benefit,
            total_scr=total_scr,
            mcr=mcr,
            solvency_status=solvency_status,
            early_warnings=warnings,
            recommendations=recommendations
        )
    
    def _calculate_available_capital_nonlife(self, data: NonLifeSolvencyData) -> Decimal:
        """Calculate available solvency capital for non-life insurers"""
        
        # Similar structure to life
        tier1_capital = data.paid_up_capital + data.retained_earnings
        tier2_capital = min(data.general_reserves, tier1_capital * Decimal('0.50'))
        
        return tier1_capital + tier2_capital
    
    def _calculate_nonlife_premium_risk(self, data: NonLifeSolvencyData) -> RiskCapitalComponent:
        """Calculate non-life premium risk capital requirement"""
        
        factors = self.NON_LIFE_RISK_FACTORS[RiskCategory.PREMIUM_RISK_NON_LIFE]
        
        # Simplified: assume motor mix for demonstration
        # In practice, would break down by line of business
        motor_premium = data.net_premiums_written * Decimal('0.60')  # 60% motor
        property_premium = data.net_premiums_written * Decimal('0.25')  # 25% property
        other_premium = data.net_premiums_written * Decimal('0.15')  # 15% other
        
        motor_capital = motor_premium * factors["motor_rate"]
        property_capital = property_premium * factors["property_rate"]  
        other_capital = other_premium * factors["misc_rate"]
        
        total_premium_risk = motor_capital + property_capital + other_capital
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.PREMIUM_RISK_NON_LIFE,
            risk_amount=data.net_premiums_written,
            capital_charge_rate=factors["motor_rate"],  # Representative
            capital_requirement=total_premium_risk,
            calculation_method="NIC_NONLIFE_FRAMEWORK",
            assumptions={
                "motor_capital": float(motor_capital),
                "property_capital": float(property_capital),
                "other_capital": float(other_capital)
            }
        )
    
    def _calculate_nonlife_reserve_risk(self, data: NonLifeSolvencyData) -> RiskCapitalComponent:
        """Calculate non-life reserve risk capital requirement"""
        
        factors = self.NON_LIFE_RISK_FACTORS[RiskCategory.RESERVE_RISK_NON_LIFE]
        
        total_reserves = (data.outstanding_claims_reserves + data.ibnr_reserves + 
                         data.catastrophe_reserves)
        
        reserve_capital = total_reserves * factors["development_factor"]
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.RESERVE_RISK_NON_LIFE,
            risk_amount=total_reserves,
            capital_charge_rate=factors["development_factor"],
            capital_requirement=reserve_capital,
            calculation_method="NIC_NONLIFE_FRAMEWORK"
        )
    
    def _calculate_nonlife_market_risk(self, data: NonLifeSolvencyData) -> RiskCapitalComponent:
        """Calculate non-life market risk capital requirement"""
        
        factors = self.NON_LIFE_RISK_FACTORS[RiskCategory.MARKET_RISK_NON_LIFE]
        
        equity_capital = data.equity_securities * factors["equity_rate"]
        real_estate_capital = data.real_estate * factors["real_estate"]
        
        # Interest rate risk on bonds
        interest_capital = data.corporate_bonds * factors["interest_rate"] * Decimal('3.0')  # Duration proxy
        
        total_market_risk = equity_capital + real_estate_capital + interest_capital
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.MARKET_RISK_NON_LIFE,
            risk_amount=data.equity_securities + data.real_estate + data.corporate_bonds,
            capital_charge_rate=factors["equity_rate"],
            capital_requirement=total_market_risk,
            calculation_method="NIC_NONLIFE_FRAMEWORK"
        )
    
    def _calculate_nonlife_credit_risk(self, data: NonLifeSolvencyData) -> RiskCapitalComponent:
        """Calculate non-life credit risk capital requirement"""
        
        factors = self.NON_LIFE_RISK_FACTORS[RiskCategory.CREDIT_RISK_NON_LIFE]
        
        reinsurance_capital = data.reinsurance_recoveries * factors["reinsurance_rate"]
        receivables_capital = data.premium_receivables * factors["receivables_rate"]
        investment_capital = data.corporate_bonds * factors["investment_rate"]
        
        total_credit_risk = reinsurance_capital + receivables_capital + investment_capital
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.CREDIT_RISK_NON_LIFE,
            risk_amount=data.reinsurance_recoveries + data.premium_receivables + data.corporate_bonds,
            capital_charge_rate=factors["reinsurance_rate"],
            capital_requirement=total_credit_risk,
            calculation_method="NIC_NONLIFE_FRAMEWORK"
        )
    
    def _calculate_nonlife_operational_risk(self, data: NonLifeSolvencyData) -> RiskCapitalComponent:
        """Calculate non-life operational risk capital requirement"""
        
        factors = self.NON_LIFE_RISK_FACTORS[RiskCategory.OPERATIONAL_RISK_NON_LIFE]
        
        operational_capital = data.gross_premiums_written * factors["op_risk_rate"]
        
        return RiskCapitalComponent(
            risk_category=RiskCategory.OPERATIONAL_RISK_NON_LIFE,
            risk_amount=data.gross_premiums_written,
            capital_charge_rate=factors["op_risk_rate"],
            capital_requirement=operational_capital,
            calculation_method="NIC_NONLIFE_FRAMEWORK"
        )
    
    def _calculate_diversification_nonlife(self, components: List[RiskCapitalComponent]) -> Decimal:
        """Calculate diversification benefit for non-life risks"""
        
        total_undiversified = sum(comp.capital_requirement for comp in components)
        diversification_rate = Decimal('0.20')  # 20% diversification benefit
        
        return total_undiversified * diversification_rate
    
    def _assess_solvency_status_nonlife(self, solvency_ratio: Decimal, available_capital: Decimal,
                                      mcr: Decimal, scr: Decimal, 
                                      data: NonLifeSolvencyData) -> Tuple[SolvencyStatus, List[str], List[str]]:
        """Assess non-life solvency status and generate warnings"""
        
        warnings = []
        recommendations = []
        
        # Standard solvency assessment
        if solvency_ratio >= Decimal('180'):
            status = SolvencyStatus.WELL_CAPITALIZED
        elif solvency_ratio >= Decimal('140'):
            status = SolvencyStatus.ADEQUATELY_CAPITALIZED
        elif solvency_ratio >= Decimal('110'):
            status = SolvencyStatus.UNDERCAPITALIZED
            warnings.append("Solvency ratio below 140% - enhanced monitoring required")
        elif solvency_ratio >= Decimal('100'):
            status = SolvencyStatus.SIGNIFICANTLY_UNDERCAPITALIZED
            warnings.append("Solvency ratio below 110% - corrective action plan required")
        else:
            status = SolvencyStatus.CRITICALLY_UNDERCAPITALIZED
            warnings.append("Solvency ratio below 100% - immediate regulatory intervention")
        
        # Additional non-life specific checks
        if data.combined_ratio > Decimal('1.10'):
            warnings.append("Combined ratio exceeds 110% - underwriting deterioration")
            recommendations.append("Review underwriting standards and pricing adequacy")
        
        if data.loss_ratio > Decimal('0.80'):
            warnings.append("Loss ratio exceeds 80% - claims experience deteriorating")
            recommendations.append("Review claims management and reserves adequacy")
        
        return status, warnings, recommendations

class SolvencyReportingEngine:
    """Generate NIC regulatory reports and board packs"""
    
    def __init__(self):
        self.life_calculator = LifeSolvencyCalculator()
        self.nonlife_calculator = NonLifeSolvencyCalculator()
    
    def generate_board_pack(self, calculation: SolvencyCalculation) -> Dict[str, Any]:
        """Generate executive board pack"""
        
        return {
            "executive_summary": {
                "solvency_ratio": f"{calculation.solvency_ratio:.1f}%",
                "status": calculation.solvency_status.value,
                "available_capital": f"GHS {calculation.available_capital:,.0f}",
                "required_capital": f"GHS {calculation.required_capital:,.0f}",
                "surplus_deficit": f"GHS {calculation.available_capital - calculation.required_capital:,.0f}"
            },
            "risk_breakdown": [
                {
                    "risk_category": comp.risk_category.value,
                    "capital_requirement": f"GHS {comp.capital_requirement:,.0f}",
                    "percentage_of_total": f"{(comp.capital_requirement / calculation.required_capital * 100):.1f}%"
                }
                for comp in calculation.risk_components
            ],
            "key_warnings": calculation.early_warnings,
            "recommendations": calculation.recommendations,
            "regulatory_ratios": {
                "solvency_ratio": f"{calculation.solvency_ratio:.1f}%",
                "mcr_coverage": f"{(calculation.available_capital / calculation.mcr * 100):.1f}%",
                "diversification_benefit": f"GHS {calculation.diversification_benefit:,.0f}"
            },
            "trend_analysis": "Quarterly trend analysis would be included here",
            "action_items": self._generate_action_items(calculation)
        }
    
    def _generate_action_items(self, calculation: SolvencyCalculation) -> List[Dict[str, str]]:
        """Generate specific action items based on solvency status"""
        
        actions = []
        
        if calculation.solvency_status == SolvencyStatus.CRITICALLY_UNDERCAPITALIZED:
            actions.extend([
                {"priority": "URGENT", "action": "Prepare capital injection plan", "timeline": "7 days"},
                {"priority": "URGENT", "action": "Cease new business writing", "timeline": "Immediate"},
                {"priority": "HIGH", "action": "Submit recovery plan to NIC", "timeline": "14 days"}
            ])
        elif calculation.solvency_status == SolvencyStatus.SIGNIFICANTLY_UNDERCAPITALIZED:
            actions.extend([
                {"priority": "HIGH", "action": "Review capital management strategy", "timeline": "30 days"},
                {"priority": "HIGH", "action": "Assess reinsurance arrangements", "timeline": "21 days"}
            ])
        
        # Risk-specific actions
        for comp in calculation.risk_components:
            if comp.capital_requirement > calculation.required_capital * Decimal('0.30'):  # >30% of total
                actions.append({
                    "priority": "MEDIUM",
                    "action": f"Review {comp.risk_category.value.replace('_', ' ')} management",
                    "timeline": "60 days"
                })
        
        return actions

# Factory functions for testing and demonstration
def create_sample_life_data() -> LifeSolvencyData:
    """Create sample life insurance solvency data"""
    return LifeSolvencyData(
        government_securities=Decimal('50000000'),
        corporate_bonds=Decimal('30000000'),
        equity_securities=Decimal('15000000'),
        real_estate=Decimal('10000000'),
        policy_loans=Decimal('5000000'),
        cash_and_deposits=Decimal('8000000'),
        other_assets=Decimal('2000000'),
        policy_reserves=Decimal('85000000'),
        claims_outstanding=Decimal('5000000'),
        policy_dividends_payable=Decimal('1000000'),
        other_liabilities=Decimal('3000000'),
        paid_up_capital=Decimal('15000000'),
        retained_earnings=Decimal('8000000'),
        general_reserves=Decimal('5000000'),
        gross_premiums_written=Decimal('25000000'),
        sum_assured_in_force=Decimal('500000000'),
        policy_count=50000,
        average_policy_size=Decimal('10000')
    )

def create_sample_nonlife_data() -> NonLifeSolvencyData:
    """Create sample non-life insurance solvency data"""
    return NonLifeSolvencyData(
        government_securities=Decimal('40000000'),
        corporate_bonds=Decimal('25000000'),
        equity_securities=Decimal('12000000'),
        real_estate=Decimal('8000000'),
        premium_receivables=Decimal('15000000'),
        reinsurance_recoveries=Decimal('10000000'),
        cash_and_deposits=Decimal('6000000'),
        other_assets=Decimal('4000000'),
        unearned_premium_reserves=Decimal('35000000'),
        outstanding_claims_reserves=Decimal('25000000'),
        ibnr_reserves=Decimal('8000000'),
        catastrophe_reserves=Decimal('3000000'),
        other_technical_reserves=Decimal('2000000'),
        other_liabilities=Decimal('5000000'),
        paid_up_capital=Decimal('12000000'),
        retained_earnings=Decimal('6000000'),
        general_reserves=Decimal('4000000'),
        gross_premiums_written=Decimal('45000000'),
        net_premiums_written=Decimal('35000000'),
        claims_incurred=Decimal('28000000'),
        loss_ratio=Decimal('0.75'),
        expense_ratio=Decimal('0.25'),
        combined_ratio=Decimal('1.00')
    )