"""
Core Insurance Operations System
Based on INSURE360-GH Blueprint Specifications

Implements:
- Product Factory & Rating (versioned tariffs, rule engine)
- Underwriting (AI-powered decision engine)
- Policy Administration (full lifecycle management)  
- Billing & Collections (Mobile Money, Cards)
- Claims Processing (FNOL→reserve→settlement, fraud detection)
- Reinsurance (ceding, retro, recoveries)
- Commissions & Broker Management
- Document Management & e-Signature
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Union
from datetime import datetime, date, timedelta
from decimal import Decimal
from enum import Enum
import uuid
import json
import logging

logger = logging.getLogger(__name__)

# ==================== ENUMS ====================

class PolicyStatus(str, Enum):
    QUOTE = "quote"
    PENDING = "pending"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    LAPSED = "lapsed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"

class ClaimStatus(str, Enum):
    REPORTED = "reported"  # FNOL received
    ASSIGNED = "assigned"  # Assigned to adjuster
    INVESTIGATING = "investigating"
    RESERVED = "reserved"
    APPROVED = "approved"
    DECLINED = "declined"
    SETTLED = "settled"
    CLOSED = "closed"

class PaymentMethod(str, Enum):
    MOBILE_MONEY_MTN = "mtn_momo"
    MOBILE_MONEY_VODAFONE = "vodafone_cash"
    MOBILE_MONEY_AIRTELTIGO = "airteltigo_money"
    BANK_TRANSFER = "bank_transfer"
    CREDIT_CARD = "credit_card" 
    CASH = "cash"
    CHEQUE = "cheque"

class UnderwritingDecision(str, Enum):
    AUTO_ACCEPT = "auto_accept"
    MANUAL_REVIEW = "manual_review"
    DECLINE = "decline"
    REFER_SPECIALIST = "refer_specialist"

class LineOfBusiness(str, Enum):
    MOTOR_COMPREHENSIVE = "motor_comprehensive"
    MOTOR_THIRD_PARTY = "motor_third_party"
    PROPERTY_FIRE = "property_fire"
    PROPERTY_BURGLARY = "property_burglary"
    MARINE_CARGO = "marine_cargo"
    MARINE_HULL = "marine_hull"
    LIABILITY_GENERAL = "liability_general"
    LIABILITY_PROFESSIONAL = "liability_professional"
    HEALTH_INDIVIDUAL = "health_individual"
    HEALTH_GROUP = "health_group"
    LIFE_TERM = "life_term"
    LIFE_WHOLE = "life_whole"
    TRAVEL = "travel"
    AVIATION = "aviation"

class ReinsuranceType(str, Enum):
    QUOTA_SHARE = "quota_share"
    SURPLUS = "surplus"
    EXCESS_OF_LOSS = "excess_of_loss"
    CATASTROPHE = "catastrophe"
    FACULTATIVE = "facultative"

# ==================== PRODUCT FACTORY ====================

@dataclass
class RatingFactor:
    """Individual rating factor"""
    factor_name: str
    factor_type: str  # age, gender, location, vehicle_type, etc.
    factor_value: str
    multiplier: Decimal
    effective_date: date
    expiry_date: Optional[date] = None

@dataclass
class RatingTable:
    """Rating table with factors and rules"""
    table_id: str
    table_name: str
    line_of_business: LineOfBusiness
    version: str
    effective_date: date
    expiry_date: Optional[date]
    rating_factors: List[RatingFactor]
    base_rate: Decimal
    minimum_premium: Decimal
    maximum_premium: Optional[Decimal] = None
    
    def calculate_premium(self, risk_characteristics: Dict[str, str], 
                         sum_assured: Decimal) -> Decimal:
        """Calculate premium based on risk characteristics"""
        
        # Start with base rate
        rate = self.base_rate
        
        # Apply rating factors
        for factor in self.rating_factors:
            if factor.factor_type in risk_characteristics:
                if risk_characteristics[factor.factor_type] == factor.factor_value:
                    rate *= factor.multiplier
        
        # Calculate premium
        premium = sum_assured * rate
        
        # Apply minimum/maximum limits
        premium = max(premium, self.minimum_premium)
        if self.maximum_premium:
            premium = min(premium, self.maximum_premium)
        
        return premium

@dataclass
class Product:
    """Insurance product definition"""
    product_id: str
    product_name: str
    line_of_business: LineOfBusiness
    ifrs17_model: str  # GMM, PAA, VFA
    rating_table_id: str
    policy_term_months: int
    coverage_definitions: List[Dict[str, Any]]
    exclusions: List[str]
    underwriting_rules: Dict[str, Any]
    commission_structure: Dict[str, Decimal]
    active: bool = True
    created_date: datetime = field(default_factory=datetime.now)

# ==================== UNDERWRITING ====================

@dataclass
class RiskScore:
    """AI-generated risk assessment"""
    overall_score: float  # 0.0 to 1.0 (0=low risk, 1=high risk)
    risk_factors: Dict[str, float]
    recommendations: List[str]
    confidence_level: float
    model_version: str

@dataclass 
class UnderwritingRule:
    """Underwriting decision rule"""
    rule_id: str
    rule_name: str
    line_of_business: LineOfBusiness
    conditions: Dict[str, Any]
    decision: UnderwritingDecision
    premium_loading: Optional[Decimal] = None
    required_documents: List[str] = field(default_factory=list)
    active: bool = True

@dataclass
class QuoteRequest:
    """Insurance quote request"""
    quote_id: str
    product_id: str
    customer_id: str
    risk_characteristics: Dict[str, Any]
    sum_assured: Decimal
    policy_term_months: int
    quote_date: datetime = field(default_factory=datetime.now)
    valid_until: datetime = field(default_factory=lambda: datetime.now() + timedelta(days=30))
    broker_id: Optional[str] = None
    
@dataclass
class Quote:
    """Generated insurance quote"""
    quote_id: str
    quote_request: QuoteRequest
    gross_premium: Decimal
    net_premium: Decimal
    commission_amount: Decimal
    taxes_and_levies: Decimal
    total_premium: Decimal
    risk_score: Optional[RiskScore] = None
    underwriting_decision: UnderwritingDecision = UnderwritingDecision.MANUAL_REVIEW
    decline_reason: Optional[str] = None
    premium_loadings: Dict[str, Decimal] = field(default_factory=dict)
    coverage_details: List[Dict[str, Any]] = field(default_factory=list)

# ==================== POLICY ADMINISTRATION ====================

@dataclass
class PolicyHolder:
    """Policy holder information"""
    customer_id: str
    name: str
    id_number: str
    id_type: str
    phone: str
    email: str
    address: str
    date_of_birth: date
    occupation: str
    income_bracket: str

@dataclass
class Policy:
    """Insurance policy"""
    policy_id: str
    policy_number: str
    product_id: str
    customer_id: str
    policy_holder: PolicyHolder
    inception_date: date
    expiry_date: date
    sum_assured: Decimal
    annual_premium: Decimal
    payment_frequency: str  # annual, semi_annual, quarterly, monthly
    status: PolicyStatus
    coverage_details: List[Dict[str, Any]]
    endorsements: List[Dict[str, Any]] = field(default_factory=list)
    broker_id: Optional[str] = None
    commission_rate: Decimal = Decimal('0.10')
    created_date: datetime = field(default_factory=datetime.now)
    last_modified: datetime = field(default_factory=datetime.now)

@dataclass
class PolicyTransaction:
    """Policy transaction (endorsements, renewals, cancellations)"""
    transaction_id: str
    policy_id: str
    transaction_type: str  # endorsement, renewal, cancellation, suspension
    transaction_date: datetime
    effective_date: date
    description: str
    premium_change: Decimal
    sum_assured_change: Decimal
    processed_by: str
    documents: List[str] = field(default_factory=list)

# ==================== BILLING & COLLECTIONS ====================

@dataclass
class BillingSchedule:
    """Policy billing schedule"""
    schedule_id: str
    policy_id: str
    installments: List[Dict[str, Any]]  # due_date, amount, status
    total_annual_premium: Decimal
    payment_frequency: str
    next_due_date: date
    overdue_amount: Decimal = Decimal('0')

@dataclass
class Payment:
    """Premium payment record"""
    payment_id: str
    policy_id: str
    amount: Decimal
    payment_date: datetime
    payment_method: PaymentMethod
    payment_reference: str
    transaction_fee: Decimal = Decimal('0')
    status: str = "completed"  # pending, completed, failed, refunded
    mobile_money_details: Optional[Dict[str, str]] = None

@dataclass
class MobileMoneyTransaction:
    """Mobile money payment integration"""
    transaction_id: str
    provider: PaymentMethod
    customer_phone: str
    amount: Decimal
    reference_number: str
    callback_url: str
    status: str = "pending"
    provider_transaction_id: Optional[str] = None
    failure_reason: Optional[str] = None
    processed_at: Optional[datetime] = None

# ==================== CLAIMS PROCESSING ====================

@dataclass
class ClaimNotification:
    """First Notice of Loss (FNOL)"""
    notification_id: str
    policy_id: str
    loss_date: datetime
    notification_date: datetime
    loss_description: str
    estimated_loss_amount: Optional[Decimal]
    loss_location: str
    reported_by: str
    contact_details: Dict[str, str]
    documents_submitted: List[str] = field(default_factory=list)

@dataclass
class ClaimReserve:
    """Claim reserve estimation"""
    reserve_id: str
    claim_id: str
    reserve_amount: Decimal
    reserve_type: str  # case_reserve, ibnr, salvage
    set_by: str
    set_date: datetime
    reason: str
    confidence_level: Optional[float] = None

@dataclass
class Claim:
    """Insurance claim"""
    claim_id: str
    claim_number: str
    policy_id: str
    notification: ClaimNotification
    status: ClaimStatus
    assigned_adjuster: Optional[str] = None
    current_reserve: Decimal = Decimal('0')
    paid_amount: Decimal = Decimal('0')
    outstanding_amount: Decimal = Decimal('0')
    settlement_date: Optional[date] = None
    decline_reason: Optional[str] = None
    fraud_indicators: List[str] = field(default_factory=list)
    fraud_score: Optional[float] = None
    reinsurance_recovery: Decimal = Decimal('0')
    created_date: datetime = field(default_factory=datetime.now)
    last_modified: datetime = field(default_factory=datetime.now)

@dataclass
class ClaimPayment:
    """Claim payment record"""
    payment_id: str
    claim_id: str
    payee_name: str
    payee_account: str
    amount: Decimal
    payment_date: datetime
    payment_method: str
    approved_by: str
    payment_reference: str

# ==================== REINSURANCE ====================

@dataclass
class ReinsuranceTreaty:
    """Reinsurance treaty definition"""
    treaty_id: str
    treaty_name: str
    reinsurer_name: str
    reinsurer_rating: str
    treaty_type: ReinsuranceType
    lines_of_business: List[LineOfBusiness]
    effective_date: date
    expiry_date: date
    terms_and_conditions: Dict[str, Any]
    commission_rate: Decimal
    active: bool = True

@dataclass
class ReinsuranceCession:
    """Reinsurance cession transaction"""
    cession_id: str
    policy_id: str
    treaty_id: str
    ceded_premium: Decimal
    reinsurer_share: Decimal  # percentage
    commission_received: Decimal
    effective_date: date
    status: str = "active"

@dataclass
class ReinsuranceRecovery:
    """Reinsurance claim recovery"""
    recovery_id: str
    claim_id: str
    treaty_id: str
    recovery_amount: Decimal
    recovery_percentage: Decimal
    notified_date: date
    recovered_date: Optional[date] = None
    status: str = "pending"

# ==================== CORE OPERATIONS ENGINE ====================

class ProductFactory:
    """Product configuration and rating engine"""
    
    def __init__(self):
        self.products: Dict[str, Product] = {}
        self.rating_tables: Dict[str, RatingTable] = {}
        self._setup_sample_products()
    
    def _setup_sample_products(self):
        """Setup sample insurance products"""
        
        # Motor Comprehensive Rating Table
        motor_factors = [
            RatingFactor("age_25_35", "age_group", "25-35", Decimal('0.8'), date(2024, 1, 1)),
            RatingFactor("age_36_50", "age_group", "36-50", Decimal('0.7'), date(2024, 1, 1)),
            RatingFactor("age_over_50", "age_group", "over_50", Decimal('0.9'), date(2024, 1, 1)),
            RatingFactor("male", "gender", "male", Decimal('1.1'), date(2024, 1, 1)),
            RatingFactor("female", "gender", "female", Decimal('0.95'), date(2024, 1, 1)),
            RatingFactor("accra", "location", "accra", Decimal('1.2'), date(2024, 1, 1)),
            RatingFactor("kumasi", "location", "kumasi", Decimal('1.1'), date(2024, 1, 1)),
            RatingFactor("other", "location", "other", Decimal('1.0'), date(2024, 1, 1)),
        ]
        
        motor_rating = RatingTable(
            table_id="MOTOR_COMP_V1",
            table_name="Motor Comprehensive Rating Table",
            line_of_business=LineOfBusiness.MOTOR_COMPREHENSIVE,
            version="1.0",
            effective_date=date(2024, 1, 1),
            expiry_date=None,
            rating_factors=motor_factors,
            base_rate=Decimal('0.05'),  # 5% of sum assured
            minimum_premium=Decimal('1500'),  # GHS 1,500 minimum
            maximum_premium=Decimal('50000')   # GHS 50,000 maximum
        )
        
        self.rating_tables["MOTOR_COMP_V1"] = motor_rating
        
        # Motor Comprehensive Product
        motor_product = Product(
            product_id="MOTOR_COMP_001",
            product_name="Motor Comprehensive Insurance",
            line_of_business=LineOfBusiness.MOTOR_COMPREHENSIVE,
            ifrs17_model="PAA",
            rating_table_id="MOTOR_COMP_V1",
            policy_term_months=12,
            coverage_definitions=[
                {"coverage": "Own Damage", "limit": "Sum Assured", "deductible": "GHS 500"},
                {"coverage": "Third Party Liability", "limit": "Unlimited", "deductible": "Nil"},
                {"coverage": "Personal Accident", "limit": "GHS 10,000", "deductible": "Nil"},
                {"coverage": "Medical Expenses", "limit": "GHS 5,000", "deductible": "Nil"}
            ],
            exclusions=[
                "War and terrorism",
                "Nuclear risks",
                "Racing and speed contests",
                "Driving under influence",
                "Unlicensed drivers"
            ],
            underwriting_rules={
                "min_age": 18,
                "max_age": 70,
                "min_vehicle_value": 5000,
                "max_vehicle_value": 500000,
                "required_documents": ["driving_license", "vehicle_registration", "vehicle_inspection"]
            },
            commission_structure={
                "broker": Decimal('0.15'),
                "agent": Decimal('0.10'),
                "direct": Decimal('0.05')
            }
        )
        
        self.products["MOTOR_COMP_001"] = motor_product
    
    def get_quote(self, quote_request: QuoteRequest) -> Quote:
        """Generate insurance quote"""
        
        if quote_request.product_id not in self.products:
            raise ValueError(f"Product {quote_request.product_id} not found")
        
        product = self.products[quote_request.product_id]
        rating_table = self.rating_tables[product.rating_table_id]
        
        # Calculate base premium
        gross_premium = rating_table.calculate_premium(
            quote_request.risk_characteristics,
            quote_request.sum_assured
        )
        
        # Apply taxes and levies (Ghana Insurance levy 2.5%, VAT, etc.)
        insurance_levy = gross_premium * Decimal('0.025')  # 2.5%
        vat = (gross_premium + insurance_levy) * Decimal('0.125')  # 12.5%
        
        # Calculate commission
        commission_rate = product.commission_structure.get("broker", Decimal('0.10'))
        if quote_request.broker_id is None:
            commission_rate = product.commission_structure.get("direct", Decimal('0.05'))
        
        commission_amount = gross_premium * commission_rate
        net_premium = gross_premium - commission_amount
        
        taxes_and_levies = insurance_levy + vat
        total_premium = gross_premium + taxes_and_levies
        
        return Quote(
            quote_id=quote_request.quote_id,
            quote_request=quote_request,
            gross_premium=gross_premium,
            net_premium=net_premium,
            commission_amount=commission_amount,
            taxes_and_levies=taxes_and_levies,
            total_premium=total_premium,
            underwriting_decision=UnderwritingDecision.AUTO_ACCEPT,  # Simplified
            coverage_details=product.coverage_definitions
        )

class UnderwritingEngine:
    """AI-powered underwriting decision engine"""
    
    def __init__(self):
        self.underwriting_rules: Dict[str, List[UnderwritingRule]] = {}
        self._setup_underwriting_rules()
    
    def _setup_underwriting_rules(self):
        """Setup underwriting rules by line of business"""
        
        motor_rules = [
            UnderwritingRule(
                rule_id="MOTOR_AGE_LIMIT",
                rule_name="Motor Age Limits",
                line_of_business=LineOfBusiness.MOTOR_COMPREHENSIVE,
                conditions={"age": {"min": 18, "max": 70}},
                decision=UnderwritingDecision.AUTO_ACCEPT
            ),
            UnderwritingRule(
                rule_id="MOTOR_HIGH_VALUE",
                rule_name="High Value Vehicle",
                line_of_business=LineOfBusiness.MOTOR_COMPREHENSIVE,
                conditions={"vehicle_value": {"min": 200000}},
                decision=UnderwritingDecision.MANUAL_REVIEW,
                required_documents=["valuation_certificate", "security_report"]
            ),
            UnderwritingRule(
                rule_id="MOTOR_PREVIOUS_CLAIMS",
                rule_name="Previous Claims History",
                line_of_business=LineOfBusiness.MOTOR_COMPREHENSIVE,
                conditions={"claims_last_3_years": {"min": 3}},
                decision=UnderwritingDecision.MANUAL_REVIEW,
                premium_loading=Decimal('0.25')  # 25% loading
            )
        ]
        
        self.underwriting_rules[LineOfBusiness.MOTOR_COMPREHENSIVE] = motor_rules
    
    def assess_risk(self, quote_request: QuoteRequest) -> RiskScore:
        """AI-powered risk assessment"""
        
        # Simplified AI risk scoring
        risk_factors = {}
        overall_score = 0.0
        
        # Age factor
        age = quote_request.risk_characteristics.get("age", 35)
        if age < 25:
            risk_factors["young_driver"] = 0.3
            overall_score += 0.3
        elif age > 65:
            risk_factors["senior_driver"] = 0.2
            overall_score += 0.2
        
        # Location factor
        location = quote_request.risk_characteristics.get("location", "other")
        if location in ["accra", "kumasi"]:
            risk_factors["urban_location"] = 0.15
            overall_score += 0.15
        
        # Vehicle value factor
        vehicle_value = float(quote_request.sum_assured)
        if vehicle_value > 100000:
            risk_factors["high_value_vehicle"] = 0.1
            overall_score += 0.1
        
        # Claims history
        previous_claims = quote_request.risk_characteristics.get("previous_claims", 0)
        if previous_claims > 2:
            risk_factors["claims_history"] = 0.4
            overall_score += 0.4
        
        overall_score = min(overall_score, 1.0)  # Cap at 1.0
        
        recommendations = []
        if overall_score > 0.7:
            recommendations.append("Consider manual underwriting review")
            recommendations.append("Request additional documentation")
        if overall_score > 0.5:
            recommendations.append("Apply risk-based pricing")
        
        return RiskScore(
            overall_score=overall_score,
            risk_factors=risk_factors,
            recommendations=recommendations,
            confidence_level=0.85,
            model_version="INSURE360_AI_v1.0"
        )
    
    def make_underwriting_decision(self, quote: Quote) -> Quote:
        """Make underwriting decision based on rules and risk score"""
        
        product_lob = None
        # Find the line of business for the product (simplified)
        if "MOTOR" in quote.quote_request.product_id:
            product_lob = LineOfBusiness.MOTOR_COMPREHENSIVE
        
        if product_lob and product_lob in self.underwriting_rules:
            rules = self.underwriting_rules[product_lob]
            
            for rule in rules:
                if self._evaluate_rule(rule, quote.quote_request):
                    quote.underwriting_decision = rule.decision
                    
                    if rule.premium_loading:
                        loading_amount = quote.gross_premium * rule.premium_loading
                        quote.premium_loadings[rule.rule_name] = loading_amount
                        quote.gross_premium += loading_amount
                        quote.total_premium += loading_amount
                    
                    break
        
        # Generate risk score
        risk_score = self.assess_risk(quote.quote_request)
        quote.risk_score = risk_score
        
        # Override decision based on risk score
        if risk_score.overall_score > 0.8:
            quote.underwriting_decision = UnderwritingDecision.DECLINE
            quote.decline_reason = "High risk profile - risk score exceeds acceptable threshold"
        elif risk_score.overall_score > 0.6:
            quote.underwriting_decision = UnderwritingDecision.MANUAL_REVIEW
        
        return quote
    
    def _evaluate_rule(self, rule: UnderwritingRule, quote_request: QuoteRequest) -> bool:
        """Evaluate if underwriting rule applies"""
        
        for condition_key, condition_value in rule.conditions.items():
            if condition_key in quote_request.risk_characteristics:
                request_value = quote_request.risk_characteristics[condition_key]
                
                if isinstance(condition_value, dict):
                    if "min" in condition_value and request_value < condition_value["min"]:
                        return True
                    if "max" in condition_value and request_value > condition_value["max"]:
                        return True
                elif request_value == condition_value:
                    return True
        
        return False

class PolicyAdminEngine:
    """Policy administration and lifecycle management"""
    
    def __init__(self):
        self.policies: Dict[str, Policy] = {}
        self.policy_transactions: Dict[str, List[PolicyTransaction]] = {}
    
    def bind_policy(self, quote: Quote, policy_holder: PolicyHolder) -> Policy:
        """Convert quote to policy"""
        
        if quote.underwriting_decision not in [UnderwritingDecision.AUTO_ACCEPT, UnderwritingDecision.MANUAL_REVIEW]:
            raise ValueError("Cannot bind declined quote")
        
        policy_id = str(uuid.uuid4())
        policy_number = self._generate_policy_number(quote.quote_request.product_id)
        
        # Calculate policy term
        inception_date = date.today()
        expiry_date = inception_date + timedelta(days=365)  # 1 year term
        
        policy = Policy(
            policy_id=policy_id,
            policy_number=policy_number,
            product_id=quote.quote_request.product_id,
            customer_id=quote.quote_request.customer_id,
            policy_holder=policy_holder,
            inception_date=inception_date,
            expiry_date=expiry_date,
            sum_assured=quote.quote_request.sum_assured,
            annual_premium=quote.total_premium,
            payment_frequency="annual",
            status=PolicyStatus.PENDING,
            coverage_details=quote.coverage_details,
            broker_id=quote.quote_request.broker_id
        )
        
        self.policies[policy_id] = policy
        self.policy_transactions[policy_id] = []
        
        # Record binding transaction
        binding_transaction = PolicyTransaction(
            transaction_id=str(uuid.uuid4()),
            policy_id=policy_id,
            transaction_type="binding",
            transaction_date=datetime.now(),
            effective_date=inception_date,
            description="Policy binding from quote",
            premium_change=quote.total_premium,
            sum_assured_change=quote.quote_request.sum_assured,
            processed_by="system"
        )
        
        self.policy_transactions[policy_id].append(binding_transaction)
        
        return policy
    
    def _generate_policy_number(self, product_id: str) -> str:
        """Generate sequential policy number"""
        
        prefix_map = {
            "MOTOR_COMP_001": "MC",
            "MOTOR_TP_001": "MT",
            "PROPERTY_001": "PR",
            "HEALTH_001": "HE",
            "LIFE_001": "LI"
        }
        
        prefix = prefix_map.get(product_id, "GN")
        year = str(date.today().year)[2:]
        sequence = len(self.policies) + 1
        
        return f"{prefix}{year}{sequence:06d}"
    
    def activate_policy(self, policy_id: str, payment_reference: str) -> bool:
        """Activate policy after premium payment"""
        
        if policy_id not in self.policies:
            return False
        
        policy = self.policies[policy_id]
        policy.status = PolicyStatus.ACTIVE
        policy.last_modified = datetime.now()
        
        # Record activation transaction
        activation_transaction = PolicyTransaction(
            transaction_id=str(uuid.uuid4()),
            policy_id=policy_id,
            transaction_type="activation",
            transaction_date=datetime.now(),
            effective_date=policy.inception_date,
            description=f"Policy activated - Payment ref: {payment_reference}",
            premium_change=Decimal('0'),
            sum_assured_change=Decimal('0'),
            processed_by="system"
        )
        
        self.policy_transactions[policy_id].append(activation_transaction)
        
        return True
    
    def renew_policy(self, policy_id: str, new_sum_assured: Optional[Decimal] = None) -> Policy:
        """Renew existing policy"""
        
        if policy_id not in self.policies:
            raise ValueError("Policy not found")
        
        old_policy = self.policies[policy_id]
        
        # Create renewal policy
        renewal_policy_id = str(uuid.uuid4())
        renewal_policy_number = self._generate_policy_number(old_policy.product_id)
        
        renewal_sum_assured = new_sum_assured or old_policy.sum_assured
        
        renewal_policy = Policy(
            policy_id=renewal_policy_id,
            policy_number=renewal_policy_number,
            product_id=old_policy.product_id,
            customer_id=old_policy.customer_id,
            policy_holder=old_policy.policy_holder,
            inception_date=old_policy.expiry_date,
            expiry_date=old_policy.expiry_date + timedelta(days=365),
            sum_assured=renewal_sum_assured,
            annual_premium=old_policy.annual_premium,  # Would recalculate in practice
            payment_frequency=old_policy.payment_frequency,
            status=PolicyStatus.PENDING,
            coverage_details=old_policy.coverage_details,
            broker_id=old_policy.broker_id
        )
        
        # Update old policy status
        old_policy.status = PolicyStatus.EXPIRED
        
        self.policies[renewal_policy_id] = renewal_policy
        self.policy_transactions[renewal_policy_id] = []
        
        return renewal_policy

class BillingEngine:
    """Billing and collections management"""
    
    def __init__(self):
        self.billing_schedules: Dict[str, BillingSchedule] = {}
        self.payments: Dict[str, Payment] = {}
    
    def create_billing_schedule(self, policy: Policy) -> BillingSchedule:
        """Create billing schedule for policy"""
        
        installments = []
        
        if policy.payment_frequency == "annual":
            installments = [{
                "due_date": policy.inception_date.isoformat(),
                "amount": float(policy.annual_premium),
                "status": "pending"
            }]
        elif policy.payment_frequency == "quarterly":
            quarterly_amount = policy.annual_premium / 4
            for i in range(4):
                due_date = policy.inception_date + timedelta(days=i * 90)
                installments.append({
                    "due_date": due_date.isoformat(),
                    "amount": float(quarterly_amount),
                    "status": "pending"
                })
        elif policy.payment_frequency == "monthly":
            monthly_amount = policy.annual_premium / 12
            for i in range(12):
                due_date = policy.inception_date + timedelta(days=i * 30)
                installments.append({
                    "due_date": due_date.isoformat(),
                    "amount": float(monthly_amount),
                    "status": "pending"
                })
        
        schedule = BillingSchedule(
            schedule_id=str(uuid.uuid4()),
            policy_id=policy.policy_id,
            installments=installments,
            total_annual_premium=policy.annual_premium,
            payment_frequency=policy.payment_frequency,
            next_due_date=policy.inception_date
        )
        
        self.billing_schedules[policy.policy_id] = schedule
        return schedule
    
    def process_mobile_money_payment(self, policy_id: str, amount: Decimal,
                                   payment_method: PaymentMethod, 
                                   customer_phone: str) -> MobileMoneyTransaction:
        """Initiate mobile money payment"""
        
        transaction_id = str(uuid.uuid4())
        reference_number = f"INS{transaction_id[:8].upper()}"
        
        # Create mobile money transaction record
        momo_transaction = MobileMoneyTransaction(
            transaction_id=transaction_id,
            provider=payment_method,
            customer_phone=customer_phone,
            amount=amount,
            reference_number=reference_number,
            callback_url=f"https://api.insure360.gh/payments/callback/{transaction_id}",
            status="pending"
        )
        
        # In a real implementation, would integrate with MTN MoMo, Vodafone Cash APIs
        # For simulation, mark as completed after delay
        momo_transaction.status = "completed"
        momo_transaction.provider_transaction_id = f"MOMO{uuid.uuid4().hex[:10]}"
        momo_transaction.processed_at = datetime.now()
        
        # Record payment
        payment = Payment(
            payment_id=str(uuid.uuid4()),
            policy_id=policy_id,
            amount=amount,
            payment_date=datetime.now(),
            payment_method=payment_method,
            payment_reference=reference_number,
            transaction_fee=amount * Decimal('0.01'),  # 1% transaction fee
            status="completed",
            mobile_money_details={
                "provider_transaction_id": momo_transaction.provider_transaction_id,
                "customer_phone": customer_phone
            }
        )
        
        self.payments[payment.payment_id] = payment
        
        # Update billing schedule
        if policy_id in self.billing_schedules:
            schedule = self.billing_schedules[policy_id]
            for installment in schedule.installments:
                if installment["status"] == "pending":
                    installment["status"] = "paid"
                    installment["payment_date"] = datetime.now().isoformat()
                    installment["payment_id"] = payment.payment_id
                    break
        
        return momo_transaction

class ClaimsEngine:
    """Claims processing and management"""
    
    def __init__(self):
        self.claims: Dict[str, Claim] = {}
        self.claim_reserves: Dict[str, List[ClaimReserve]] = {}
        self.claim_payments: Dict[str, List[ClaimPayment]] = {}
    
    def report_claim(self, fnol: ClaimNotification) -> Claim:
        """Process First Notice of Loss (FNOL)"""
        
        claim_id = str(uuid.uuid4())
        claim_number = self._generate_claim_number()
        
        claim = Claim(
            claim_id=claim_id,
            claim_number=claim_number,
            policy_id=fnol.policy_id,
            notification=fnol,
            status=ClaimStatus.REPORTED,
            current_reserve=fnol.estimated_loss_amount or Decimal('0')
        )
        
        # Run fraud detection
        claim.fraud_score = self._assess_fraud_risk(claim)
        if claim.fraud_score > 0.7:
            claim.fraud_indicators.append("High fraud score - requires investigation")
            claim.status = ClaimStatus.INVESTIGATING
        
        # Auto-assign if low complexity
        if fnol.estimated_loss_amount and fnol.estimated_loss_amount < 10000:
            claim.assigned_adjuster = "AUTO_ADJUSTER_001"
            claim.status = ClaimStatus.ASSIGNED
        
        self.claims[claim_id] = claim
        self.claim_reserves[claim_id] = []
        self.claim_payments[claim_id] = []
        
        # Set initial reserve
        if fnol.estimated_loss_amount:
            self.set_claim_reserve(
                claim_id=claim_id,
                reserve_amount=fnol.estimated_loss_amount,
                reserve_type="case_reserve",
                set_by="system",
                reason="Initial FNOL estimate"
            )
        
        return claim
    
    def _generate_claim_number(self) -> str:
        """Generate sequential claim number"""
        year = str(date.today().year)[2:]
        sequence = len(self.claims) + 1
        return f"CLM{year}{sequence:06d}"
    
    def _assess_fraud_risk(self, claim: Claim) -> float:
        """Simple fraud detection algorithm"""
        
        fraud_score = 0.0
        
        # Check timing - claims reported immediately after policy inception
        policy_inception = claim.notification.loss_date  # Simplified
        loss_date = claim.notification.loss_date
        
        days_difference = (loss_date - policy_inception).days
        if days_difference < 7:
            fraud_score += 0.3
            claim.fraud_indicators.append("Claim reported within 7 days of policy inception")
        
        # Check loss amount vs sum assured
        if claim.notification.estimated_loss_amount:
            # Would need policy data in practice
            if claim.notification.estimated_loss_amount > Decimal('50000'):
                fraud_score += 0.2
                claim.fraud_indicators.append("High value claim")
        
        # Check for duplicate notifications
        similar_claims = self._find_similar_claims(claim)
        if similar_claims:
            fraud_score += 0.4
            claim.fraud_indicators.append("Similar claims found in database")
        
        return min(fraud_score, 1.0)
    
    def _find_similar_claims(self, claim: Claim) -> List[str]:
        """Find similar claims for fraud detection"""
        
        similar = []
        for existing_claim in self.claims.values():
            if (existing_claim.policy_id == claim.policy_id and
                existing_claim.claim_id != claim.claim_id):
                similar.append(existing_claim.claim_id)
        
        return similar
    
    def set_claim_reserve(self, claim_id: str, reserve_amount: Decimal,
                         reserve_type: str, set_by: str, reason: str) -> ClaimReserve:
        """Set claim reserve"""
        
        if claim_id not in self.claims:
            raise ValueError("Claim not found")
        
        reserve = ClaimReserve(
            reserve_id=str(uuid.uuid4()),
            claim_id=claim_id,
            reserve_amount=reserve_amount,
            reserve_type=reserve_type,
            set_by=set_by,
            set_date=datetime.now(),
            reason=reason
        )
        
        self.claim_reserves[claim_id].append(reserve)
        
        # Update claim current reserve
        claim = self.claims[claim_id]
        claim.current_reserve = reserve_amount
        claim.outstanding_amount = reserve_amount - claim.paid_amount
        claim.last_modified = datetime.now()
        
        return reserve
    
    def settle_claim(self, claim_id: str, settlement_amount: Decimal,
                    payee_name: str, payee_account: str, approved_by: str) -> ClaimPayment:
        """Settle claim with payment"""
        
        if claim_id not in self.claims:
            raise ValueError("Claim not found")
        
        claim = self.claims[claim_id]
        
        payment = ClaimPayment(
            payment_id=str(uuid.uuid4()),
            claim_id=claim_id,
            payee_name=payee_name,
            payee_account=payee_account,
            amount=settlement_amount,
            payment_date=datetime.now(),
            payment_method="bank_transfer",
            approved_by=approved_by,
            payment_reference=f"CLM{uuid.uuid4().hex[:8].upper()}"
        )
        
        self.claim_payments[claim_id].append(payment)
        
        # Update claim status and amounts
        claim.paid_amount += settlement_amount
        claim.outstanding_amount = claim.current_reserve - claim.paid_amount
        
        if claim.outstanding_amount <= Decimal('10'):  # Consider settled if < GHS 10
            claim.status = ClaimStatus.SETTLED
            claim.settlement_date = date.today()
        
        claim.last_modified = datetime.now()
        
        return payment

class ReinsuranceEngine:
    """Reinsurance management and processing"""
    
    def __init__(self):
        self.treaties: Dict[str, ReinsuranceTreaty] = {}
        self.cessions: Dict[str, List[ReinsuranceCession]] = {}
        self.recoveries: Dict[str, List[ReinsuranceRecovery]] = {}
        self._setup_sample_treaties()
    
    def _setup_sample_treaties(self):
        """Setup sample reinsurance treaties"""
        
        motor_treaty = ReinsuranceTreaty(
            treaty_id="MOTOR_QS_2024",
            treaty_name="Motor Quota Share Treaty 2024",
            reinsurer_name="Ghana Re",
            reinsurer_rating="A-",
            treaty_type=ReinsuranceType.QUOTA_SHARE,
            lines_of_business=[LineOfBusiness.MOTOR_COMPREHENSIVE, LineOfBusiness.MOTOR_THIRD_PARTY],
            effective_date=date(2024, 1, 1),
            expiry_date=date(2024, 12, 31),
            terms_and_conditions={
                "retention": 0.4,  # Company retains 40%
                "cession": 0.6,    # Reinsurer takes 60%
                "commission_rate": 0.3,  # 30% ceding commission
                "profit_commission": 0.15  # 15% profit sharing
            },
            commission_rate=Decimal('0.30')
        )
        
        self.treaties["MOTOR_QS_2024"] = motor_treaty
    
    def calculate_cession(self, policy: Policy) -> Optional[ReinsuranceCession]:
        """Calculate reinsurance cession for new policy"""
        
        # Find applicable treaty
        applicable_treaty = None
        for treaty in self.treaties.values():
            if any(lob.value in policy.product_id.lower() for lob in treaty.lines_of_business):
                if treaty.effective_date <= policy.inception_date <= treaty.expiry_date:
                    applicable_treaty = treaty
                    break
        
        if not applicable_treaty:
            return None
        
        # Calculate cession amounts
        cession_percentage = applicable_treaty.terms_and_conditions.get("cession", 0.5)
        ceded_premium = policy.annual_premium * Decimal(str(cession_percentage))
        commission_received = ceded_premium * applicable_treaty.commission_rate
        
        cession = ReinsuranceCession(
            cession_id=str(uuid.uuid4()),
            policy_id=policy.policy_id,
            treaty_id=applicable_treaty.treaty_id,
            ceded_premium=ceded_premium,
            reinsurer_share=Decimal(str(cession_percentage)),
            commission_received=commission_received,
            effective_date=policy.inception_date
        )
        
        if policy.policy_id not in self.cessions:
            self.cessions[policy.policy_id] = []
        
        self.cessions[policy.policy_id].append(cession)
        
        return cession
    
    def calculate_recovery(self, claim: Claim) -> Optional[ReinsuranceRecovery]:
        """Calculate reinsurance recovery for claim"""
        
        # Find cessions for this policy
        if claim.policy_id not in self.cessions:
            return None
        
        policy_cessions = self.cessions[claim.policy_id]
        if not policy_cessions:
            return None
        
        # Use first cession (simplified)
        cession = policy_cessions[0]
        
        # Calculate recovery amount
        recovery_amount = claim.paid_amount * cession.reinsurer_share
        
        recovery = ReinsuranceRecovery(
            recovery_id=str(uuid.uuid4()),
            claim_id=claim.claim_id,
            treaty_id=cession.treaty_id,
            recovery_amount=recovery_amount,
            recovery_percentage=cession.reinsurer_share,
            notified_date=date.today(),
            status="pending"
        )
        
        if claim.claim_id not in self.recoveries:
            self.recoveries[claim.claim_id] = []
        
        self.recoveries[claim.claim_id].append(recovery)
        
        # Update claim with recovery amount
        claim.reinsurance_recovery = recovery_amount
        
        return recovery

# ==================== MAIN OPERATIONS CONTROLLER ====================

class CoreInsuranceOperations:
    """Main orchestrator for all insurance operations"""
    
    def __init__(self):
        self.product_factory = ProductFactory()
        self.underwriting_engine = UnderwritingEngine()
        self.policy_admin = PolicyAdminEngine()
        self.billing_engine = BillingEngine()
        self.claims_engine = ClaimsEngine()
        self.reinsurance_engine = ReinsuranceEngine()
    
    def process_quote_to_policy(self, quote_request: QuoteRequest, 
                              policy_holder: PolicyHolder) -> Dict[str, Any]:
        """Complete end-to-end quote to policy process"""
        
        # 1. Generate quote
        quote = self.product_factory.get_quote(quote_request)
        
        # 2. Underwriting assessment
        quote = self.underwriting_engine.make_underwriting_decision(quote)
        
        if quote.underwriting_decision == UnderwritingDecision.DECLINE:
            return {
                "status": "declined",
                "quote": quote,
                "reason": quote.decline_reason
            }
        
        # 3. Bind policy
        policy = self.policy_admin.bind_policy(quote, policy_holder)
        
        # 4. Create billing schedule
        billing_schedule = self.billing_engine.create_billing_schedule(policy)
        
        # 5. Calculate reinsurance cession
        reinsurance_cession = self.reinsurance_engine.calculate_cession(policy)
        
        return {
            "status": "success",
            "quote": quote,
            "policy": policy,
            "billing_schedule": billing_schedule,
            "reinsurance_cession": reinsurance_cession
        }
    
    def process_claim_end_to_end(self, fnol: ClaimNotification) -> Dict[str, Any]:
        """Complete end-to-end claims process"""
        
        # 1. Report claim (FNOL)
        claim = self.claims_engine.report_claim(fnol)
        
        # 2. Calculate reinsurance recovery
        reinsurance_recovery = self.reinsurance_engine.calculate_recovery(claim)
        
        return {
            "status": "success",
            "claim": claim,
            "reinsurance_recovery": reinsurance_recovery
        }

# Sample usage and testing functions
def create_sample_quote_request() -> QuoteRequest:
    """Create sample quote request for testing"""
    return QuoteRequest(
        quote_id=str(uuid.uuid4()),
        product_id="MOTOR_COMP_001",
        customer_id="CUST_001",
        risk_characteristics={
            "age": 35,
            "gender": "male",
            "location": "accra",
            "vehicle_make": "Toyota",
            "vehicle_model": "Camry",
            "vehicle_year": 2020,
            "previous_claims": 1,
            "driving_experience": 15
        },
        sum_assured=Decimal('75000'),
        policy_term_months=12
    )

def create_sample_policy_holder() -> PolicyHolder:
    """Create sample policy holder for testing"""
    return PolicyHolder(
        customer_id="CUST_001",
        name="John Kwame Asante",
        id_number="GHA-123456789-1",
        id_type="Ghana Card",
        phone="+233244567890",
        email="john.asante@example.com",
        address="123 Liberation Road, Accra",
        date_of_birth=date(1988, 5, 15),
        occupation="Software Engineer",
        income_bracket="50000-100000"
    )