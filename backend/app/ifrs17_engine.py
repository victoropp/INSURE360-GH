"""
IFRS17 Measurement Engine - Full Implementation
Based on INSURE360-GH Blueprint Specifications

Core IFRS17 calculations including:
- GMM/BBA, PAA, VFA models  
- Fulfilment Cash Flows (discounting)
- Risk Adjustment (confidence level)
- CSM initialization and rollforward
- Coverage unit release
- Assumption changes routing
- Onerous contract tests
- Loss component tracking
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any, Union
from datetime import datetime, date
from decimal import Decimal
from enum import Enum
import numpy as np
import logging
import json
import uuid

logger = logging.getLogger(__name__)

class IFRS17Model(str, Enum):
    GMM = "General Measurement Model"
    BBA = "Building Block Approach"  
    PAA = "Premium Allocation Approach"
    VFA = "Variable Fee Approach"

class TransitionMethod(str, Enum):
    FULL_RETROSPECTIVE = "FullRetrospective"
    MODIFIED_RETROSPECTIVE = "ModifiedRetrospective" 
    FAIR_VALUE = "FairValue"

class CashflowType(str, Enum):
    PREMIUM = "premium"
    CLAIMS = "claims"
    EXPENSES = "expenses"
    COMMISSIONS = "commissions"
    INVESTMENT = "investment"

@dataclass
class Contract:
    """Individual insurance contract"""
    id: str
    policy_id: str
    inception_date: date
    expiry_date: date
    inception_year: int
    risk_type: str
    line_of_business: str
    expected_loss_ratio: float
    coverage_units_initial: Decimal
    coverage_units_remaining: Decimal
    premium_amount: Decimal
    sum_assured: Decimal
    status: str = "active"

@dataclass
class ContractGroup:
    """IFRS17 Contract Group (Annual Cohort + Similar Risk)"""
    id: str
    portfolio_id: str
    annual_cohort_year: int
    onerous_flag: bool
    aggregation_basis: str
    ifrs17_model: IFRS17Model
    contracts: List[Contract] = field(default_factory=list)
    
    def total_coverage_units(self) -> Decimal:
        return sum(c.coverage_units_remaining for c in self.contracts)
    
    def total_premium(self) -> Decimal:
        return sum(c.premium_amount for c in self.contracts)

@dataclass
class Cashflow:
    """Individual cash flow with type and timing"""
    id: str
    contract_id: str
    group_id: str
    cf_date: date
    cf_type: CashflowType
    amount: Decimal
    currency: str = "GHS"
    actual: bool = False  # False = projected, True = actual

@dataclass
class DiscountCurve:
    """Interest rate curve for discounting"""
    id: str
    curve_type: str  # risk_free, corporate
    as_of_date: date
    currency: str
    term_structure: Dict[float, float]  # years -> rate
    
    def discount_factor(self, years: float) -> float:
        """Calculate discount factor for given time period"""
        if years <= 0:
            return 1.0
        
        # Linear interpolation between curve points
        terms = sorted(self.term_structure.keys())
        
        if years <= terms[0]:
            rate = self.term_structure[terms[0]]
        elif years >= terms[-1]:
            rate = self.term_structure[terms[-1]]
        else:
            # Find surrounding points
            lower = max(t for t in terms if t <= years)
            upper = min(t for t in terms if t > years)
            
            # Interpolate
            weight = (years - lower) / (upper - lower)
            rate = self.term_structure[lower] * (1 - weight) + self.term_structure[upper] * weight
        
        return (1 + rate) ** (-years)

@dataclass
class RiskAdjustmentParams:
    """Risk Adjustment calculation parameters"""
    id: str
    method: str  # "confidence_level", "cost_of_capital"
    confidence_level: float  # e.g., 0.75 for 75%
    cost_of_capital_rate: float
    assumptions: Dict[str, Any]

@dataclass
class CSMState:
    """Contractual Service Margin state and movements"""
    id: str
    group_id: str
    period_end: date
    opening_csm: Decimal
    services_released: Decimal
    experience_adjustment: Decimal
    assumption_change: Decimal
    finance_accretion: Decimal
    closing_csm: Decimal
    locked_in_rate: float

@dataclass
class FulfilmentCashFlows:
    """Present value of fulfilment cash flows"""
    estimates_pv: Decimal
    risk_adjustment: Decimal
    total: Decimal
    
    @property
    def liability(self) -> Decimal:
        return self.estimates_pv + self.risk_adjustment

@dataclass
class IFRS17Measurement:
    """Complete IFRS17 measurement for a contract group"""
    id: str
    group_id: str
    measurement_date: date
    ifrs17_model: IFRS17Model
    fulfilment_cashflows: FulfilmentCashFlows
    csm: Optional[CSMState] = None
    loss_component: Decimal = Decimal('0')
    insurance_contract_liability: Decimal = Decimal('0')
    
    def calculate_liability(self) -> Decimal:
        """Calculate total insurance contract liability"""
        if self.ifrs17_model == IFRS17Model.PAA:
            # PAA: Liability for Remaining Coverage + Liability for Incurred Claims
            return self.fulfilment_cashflows.liability + self.loss_component
        else:
            # GMM/VFA: FCF + CSM
            csm_amount = self.csm.closing_csm if self.csm else Decimal('0')
            return self.fulfilment_cashflows.liability + csm_amount + self.loss_component

class IFRS17Engine:
    """Main IFRS17 calculation engine"""
    
    def __init__(self):
        self.logger = logger
        
    def group_contracts(self, contracts: List[Contract]) -> List[ContractGroup]:
        """
        Group contracts per IFRS17 requirements:
        1. By portfolio (similar risks managed together)
        2. By annual cohort (inception year)
        3. Separate onerous from non-onerous at initial recognition
        """
        groups: List[ContractGroup] = []
        
        # First, bucket by similar risk (portfolio)
        portfolios = {}
        for contract in contracts:
            key = f"{contract.line_of_business}_{contract.risk_type}"
            portfolios.setdefault(key, []).append(contract)
        
        # Then by annual cohort within each portfolio
        for portfolio_key, portfolio_contracts in portfolios.items():
            annual_cohorts = {}
            for contract in portfolio_contracts:
                annual_cohorts.setdefault(contract.inception_year, []).append(contract)
            
            # Create groups by onerous vs non-onerous within each cohort
            for year, cohort_contracts in annual_cohorts.items():
                onerous_contracts = []
                non_onerous_contracts = []
                
                for contract in cohort_contracts:
                    if self._is_onerous_at_recognition(contract):
                        onerous_contracts.append(contract)
                    else:
                        non_onerous_contracts.append(contract)
                
                # Create groups
                if non_onerous_contracts:
                    group_id = f"{portfolio_key}_{year}_non_onerous"
                    groups.append(ContractGroup(
                        id=group_id,
                        portfolio_id=portfolio_key,
                        annual_cohort_year=year,
                        onerous_flag=False,
                        aggregation_basis="annual_cohort_similar_risk",
                        ifrs17_model=self._determine_ifrs17_model(non_onerous_contracts[0]),
                        contracts=non_onerous_contracts
                    ))
                
                if onerous_contracts:
                    group_id = f"{portfolio_key}_{year}_onerous"
                    groups.append(ContractGroup(
                        id=group_id,
                        portfolio_id=portfolio_key,
                        annual_cohort_year=year,
                        onerous_flag=True,
                        aggregation_basis="annual_cohort_similar_risk",
                        ifrs17_model=self._determine_ifrs17_model(onerous_contracts[0]),
                        contracts=onerous_contracts
                    ))
        
        return groups
    
    def _is_onerous_at_recognition(self, contract: Contract) -> bool:
        """Test if contract is onerous at initial recognition"""
        # Simplified onerous test: expected loss ratio > 100%
        return contract.expected_loss_ratio > 1.0
    
    def _determine_ifrs17_model(self, contract: Contract) -> IFRS17Model:
        """Determine appropriate IFRS17 measurement model"""
        # Simplified logic - in practice this would be more complex
        if contract.line_of_business in ["motor", "property", "travel"]:
            # Short-duration contracts eligible for PAA
            return IFRS17Model.PAA
        elif "investment" in contract.risk_type.lower():
            # Investment contracts with direct participation features
            return IFRS17Model.VFA
        else:
            # Default to GMM
            return IFRS17Model.GMM
    
    def calculate_present_value(self, cashflows: List[Cashflow], curve: DiscountCurve, 
                              valuation_date: date) -> Decimal:
        """Calculate present value of cash flows"""
        total_pv = Decimal('0')
        
        for cf in cashflows:
            # Calculate time to cash flow in years
            time_diff = (cf.cf_date - valuation_date).days / 365.25
            if time_diff < 0:
                continue  # Skip past cash flows
                
            # Apply discount factor
            df = curve.discount_factor(time_diff)
            pv = cf.amount * Decimal(str(df))
            total_pv += pv
            
        return total_pv
    
    def calculate_risk_adjustment(self, cashflows: List[Cashflow], 
                                params: RiskAdjustmentParams, 
                                curve: DiscountCurve,
                                valuation_date: date) -> Decimal:
        """
        Calculate Risk Adjustment using confidence level method
        """
        if params.method == "confidence_level":
            return self._ra_confidence_level(cashflows, params, curve, valuation_date)
        elif params.method == "cost_of_capital":
            return self._ra_cost_of_capital(cashflows, params, curve, valuation_date)
        else:
            raise ValueError(f"Unknown RA method: {params.method}")
    
    def _ra_confidence_level(self, cashflows: List[Cashflow], 
                           params: RiskAdjustmentParams,
                           curve: DiscountCurve,
                           valuation_date: date) -> Decimal:
        """Risk Adjustment using confidence level approach"""
        # Simplified implementation
        # In practice, would run Monte Carlo simulations
        
        base_pv = self.calculate_present_value(cashflows, curve, valuation_date)
        
        # Apply confidence level adjustment (simplified)
        volatility_factor = Decimal('0.1')  # 10% volatility assumption
        confidence_multiplier = self._get_confidence_multiplier(params.confidence_level)
        
        ra = abs(base_pv) * volatility_factor * Decimal(str(confidence_multiplier))
        return ra
    
    def _get_confidence_multiplier(self, confidence_level: float) -> float:
        """Map confidence level to multiplier (simplified)"""
        # In practice, this would be based on statistical distributions
        multipliers = {
            0.50: 0.0,
            0.60: 0.25,
            0.70: 0.52,
            0.75: 0.67,
            0.80: 0.84,
            0.85: 1.04,
            0.90: 1.28,
            0.95: 1.65
        }
        
        # Linear interpolation
        levels = sorted(multipliers.keys())
        if confidence_level in multipliers:
            return multipliers[confidence_level]
        
        # Find surrounding levels
        lower = max(l for l in levels if l <= confidence_level)
        upper = min(l for l in levels if l > confidence_level)
        
        weight = (confidence_level - lower) / (upper - lower)
        return multipliers[lower] * (1 - weight) + multipliers[upper] * weight
    
    def _ra_cost_of_capital(self, cashflows: List[Cashflow],
                          params: RiskAdjustmentParams,
                          curve: DiscountCurve,
                          valuation_date: date) -> Decimal:
        """Risk Adjustment using cost of capital approach"""
        # Simplified implementation
        base_pv = self.calculate_present_value(cashflows, curve, valuation_date)
        cost_rate = Decimal(str(params.cost_of_capital_rate))
        
        # Duration-based approximation
        avg_duration = self._calculate_duration(cashflows, valuation_date)
        ra = abs(base_pv) * cost_rate * Decimal(str(avg_duration))
        
        return ra
    
    def _calculate_duration(self, cashflows: List[Cashflow], valuation_date: date) -> float:
        """Calculate average duration of cash flows"""
        if not cashflows:
            return 0.0
        
        total_weighted_time = 0.0
        total_amount = Decimal('0')
        
        for cf in cashflows:
            time_years = (cf.cf_date - valuation_date).days / 365.25
            if time_years > 0:
                total_weighted_time += time_years * float(abs(cf.amount))
                total_amount += abs(cf.amount)
        
        return total_weighted_time / float(total_amount) if total_amount > 0 else 0.0
    
    def initialize_csm(self, group: ContractGroup, fulfilment_cf: FulfilmentCashFlows,
                      curve: DiscountCurve, valuation_date: date) -> CSMState:
        """Initialize CSM at contract inception"""
        
        # CSM = -(FCF) if FCF is negative (profitable contracts)
        # If FCF is positive, contract is onerous and CSM = 0
        
        total_premium_pv = self.calculate_present_value([
            Cashflow(
                id=str(uuid.uuid4()),
                contract_id=c.id,
                group_id=group.id,
                cf_date=c.inception_date,
                cf_type=CashflowType.PREMIUM,
                amount=c.premium_amount
            ) for c in group.contracts
        ], curve, valuation_date)
        
        initial_csm = Decimal('0')
        if fulfilment_cf.total < 0:  # Profitable contract
            initial_csm = -fulfilment_cf.total
        
        return CSMState(
            id=str(uuid.uuid4()),
            group_id=group.id,
            period_end=valuation_date,
            opening_csm=initial_csm,
            services_released=Decimal('0'),
            experience_adjustment=Decimal('0'),
            assumption_change=Decimal('0'),
            finance_accretion=Decimal('0'),
            closing_csm=initial_csm,
            locked_in_rate=0.05  # Simplified locked-in rate
        )
    
    def rollforward_csm(self, csm_state: CSMState, group: ContractGroup,
                       coverage_units_period: Decimal, 
                       assumption_changes: Decimal = Decimal('0'),
                       experience_adj: Decimal = Decimal('0')) -> CSMState:
        """Roll forward CSM for the period"""
        
        opening_csm = csm_state.closing_csm
        
        # Finance accretion
        finance_accretion = opening_csm * Decimal(str(csm_state.locked_in_rate))
        
        # Route favorable assumption changes to CSM
        assumption_change = assumption_changes if assumption_changes > 0 else Decimal('0')
        
        # Calculate service release based on coverage units
        total_future_units = group.total_coverage_units()
        services_released = Decimal('0')
        
        if total_future_units > 0 and opening_csm > 0:
            services_released = (opening_csm + finance_accretion + assumption_change) * \
                              (coverage_units_period / total_future_units)
        
        closing_csm = opening_csm + finance_accretion + assumption_change - services_released
        closing_csm = max(Decimal('0'), closing_csm)  # CSM cannot be negative
        
        return CSMState(
            id=str(uuid.uuid4()),
            group_id=group.id,
            period_end=csm_state.period_end,
            opening_csm=opening_csm,
            services_released=services_released,
            experience_adjustment=experience_adj,
            assumption_change=assumption_change,
            finance_accretion=finance_accretion,
            closing_csm=closing_csm,
            locked_in_rate=csm_state.locked_in_rate
        )
    
    def measure_paa(self, group: ContractGroup, measurement_date: date,
                   premiums_received: Decimal = Decimal('0'),
                   claims_incurred: Decimal = Decimal('0'),
                   claims_paid: Decimal = Decimal('0'),
                   acquisition_costs: Decimal = Decimal('0')) -> IFRS17Measurement:
        """Measure group under Premium Allocation Approach"""
        
        # Liability for Remaining Coverage (LRC)
        total_premium = group.total_premium()
        coverage_elapsed_factor = self._calculate_coverage_elapsed(group, measurement_date)
        services_provided = total_premium * Decimal(str(coverage_elapsed_factor))
        
        lrc = total_premium - services_provided + acquisition_costs
        
        # Liability for Incurred Claims (LIC)
        lic = claims_incurred - claims_paid
        
        # Loss component (if LRC is negative)
        loss_component = max(Decimal('0'), -lrc)
        lrc = max(Decimal('0'), lrc)
        
        # Total FCF for PAA
        fulfilment_cf = FulfilmentCashFlows(
            estimates_pv=lrc + lic,
            risk_adjustment=Decimal('0'),  # Often not material for PAA
            total=lrc + lic
        )
        
        return IFRS17Measurement(
            id=str(uuid.uuid4()),
            group_id=group.id,
            measurement_date=measurement_date,
            ifrs17_model=IFRS17Model.PAA,
            fulfilment_cashflows=fulfilment_cf,
            csm=None,  # PAA doesn't use CSM
            loss_component=loss_component,
            insurance_contract_liability=lrc + lic + loss_component
        )
    
    def _calculate_coverage_elapsed(self, group: ContractGroup, measurement_date: date) -> float:
        """Calculate proportion of coverage period elapsed"""
        if not group.contracts:
            return 0.0
        
        # Simplified: use first contract as proxy
        contract = group.contracts[0]
        total_days = (contract.expiry_date - contract.inception_date).days
        elapsed_days = (measurement_date - contract.inception_date).days
        
        return min(1.0, max(0.0, elapsed_days / total_days))
    
    def measure_gmm(self, group: ContractGroup, cashflows: List[Cashflow],
                   curve: DiscountCurve, ra_params: RiskAdjustmentParams,
                   measurement_date: date) -> IFRS17Measurement:
        """Measure group under General Measurement Model"""
        
        # Calculate fulfilment cash flows
        estimates_pv = self.calculate_present_value(cashflows, curve, measurement_date)
        risk_adjustment = self.calculate_risk_adjustment(cashflows, ra_params, curve, measurement_date)
        
        fulfilment_cf = FulfilmentCashFlows(
            estimates_pv=estimates_pv,
            risk_adjustment=risk_adjustment,
            total=estimates_pv + risk_adjustment
        )
        
        # Initialize or update CSM
        if not hasattr(group, '_csm_state') or group._csm_state is None:
            csm_state = self.initialize_csm(group, fulfilment_cf, curve, measurement_date)
        else:
            # Roll forward existing CSM
            coverage_units_period = group.total_coverage_units() * Decimal('0.25')  # Quarterly
            csm_state = self.rollforward_csm(group._csm_state, group, coverage_units_period)
        
        # Calculate loss component for onerous contracts
        loss_component = Decimal('0')
        if group.onerous_flag and fulfilment_cf.total > 0:
            loss_component = fulfilment_cf.total
        
        return IFRS17Measurement(
            id=str(uuid.uuid4()),
            group_id=group.id,
            measurement_date=measurement_date,
            ifrs17_model=IFRS17Model.GMM,
            fulfilment_cashflows=fulfilment_cf,
            csm=csm_state,
            loss_component=loss_component,
            insurance_contract_liability=fulfilment_cf.liability + csm_state.closing_csm + loss_component
        )

    def transition_adjustment(self, method: TransitionMethod, 
                            fair_value: Decimal = Decimal('0'),
                            reconstructed_liability: Decimal = Decimal('0')) -> Decimal:
        """Calculate transition adjustment for IFRS17 adoption"""
        
        if method == TransitionMethod.FULL_RETROSPECTIVE:
            return reconstructed_liability
        elif method == TransitionMethod.MODIFIED_RETROSPECTIVE:
            # Apply permitted simplifications
            return reconstructed_liability  # Simplified
        else:  # FAIR_VALUE
            return fair_value

# Factory functions for common scenarios
def create_motor_portfolio(num_contracts: int = 100) -> List[Contract]:
    """Create sample motor insurance portfolio"""
    contracts = []
    for i in range(num_contracts):
        contracts.append(Contract(
            id=f"MOT_{i+1:04d}",
            policy_id=f"POL_MOT_{i+1:04d}",
            inception_date=date(2024, 1, 1),
            expiry_date=date(2024, 12, 31),
            inception_year=2024,
            risk_type="motor_comprehensive",
            line_of_business="motor",
            expected_loss_ratio=np.random.normal(0.7, 0.1),
            coverage_units_initial=Decimal('12'),  # 12 months
            coverage_units_remaining=Decimal('12'),
            premium_amount=Decimal(str(np.random.normal(2500, 500))),
            sum_assured=Decimal(str(np.random.normal(50000, 15000)))
        ))
    return contracts

def create_sample_discount_curve() -> DiscountCurve:
    """Create sample discount curve"""
    return DiscountCurve(
        id="GHS_RISK_FREE_2024",
        curve_type="risk_free",
        as_of_date=date(2024, 12, 31),
        currency="GHS",
        term_structure={
            0.25: 0.15,  # 3M
            0.5: 0.16,   # 6M
            1.0: 0.17,   # 1Y
            2.0: 0.18,   # 2Y
            5.0: 0.19,   # 5Y
            10.0: 0.20   # 10Y
        }
    )

def create_sample_ra_params() -> RiskAdjustmentParams:
    """Create sample risk adjustment parameters"""
    return RiskAdjustmentParams(
        id="RA_GHANA_75PCT",
        method="confidence_level",
        confidence_level=0.75,
        cost_of_capital_rate=0.06,
        assumptions={
            "volatility_factor": 0.1,
            "correlation_adjustment": 0.9
        }
    )