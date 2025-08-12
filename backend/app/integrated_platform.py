"""
INSURE360-GH Integrated Platform
Complete insurance platform integrating all modules:
- IFRS17 Measurement Engine
- Subledger & GL System  
- NIC Ghana Solvency
- Core Insurance Operations
- Enterprise ERP Functions
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime, date, timedelta
from decimal import Decimal
import logging
import json
import uuid
import asyncio

# Import all our engines
from app.ifrs17_engine import (
    IFRS17Engine, Contract, ContractGroup, IFRS17Measurement,
    create_motor_portfolio, create_sample_discount_curve, create_sample_ra_params
)
from app.subledger_engine import (
    SubledgerEngine, JournalEntryType, PostingStatus, OCIPolicy,
    EventProcessor
)
from app.nic_solvency import (
    LifeSolvencyCalculator, NonLifeSolvencyCalculator, SolvencyReportingEngine,
    create_sample_life_data, create_sample_nonlife_data
)
from app.core_insurance_ops import (
    CoreInsuranceOperations, QuoteRequest, PolicyHolder, ClaimNotification,
    create_sample_quote_request, create_sample_policy_holder
)
from app.routers import journal_entries

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== RESPONSE MODELS ====================

class SystemStatus(BaseModel):
    platform: str
    version: str
    status: str
    components: Dict[str, str]
    timestamp: datetime

class QuoteResponse(BaseModel):
    quote_id: str
    gross_premium: float
    net_premium: float
    total_premium: float
    underwriting_decision: str
    risk_score: Optional[float]
    valid_until: datetime

class PolicyResponse(BaseModel):
    policy_id: str
    policy_number: str
    status: str
    inception_date: str
    expiry_date: str
    sum_assured: float
    annual_premium: float

class ClaimResponse(BaseModel):
    claim_id: str
    claim_number: str  
    status: str
    current_reserve: float
    fraud_score: Optional[float]
    reinsurance_recovery: float

class IFRS17Response(BaseModel):
    measurement_id: str
    group_id: str
    solvency_ratio: Optional[float]
    csm_balance: float
    risk_adjustment: float
    insurance_liability: float

class SolvencyResponse(BaseModel):
    solvency_ratio: float
    status: str
    available_capital: float
    required_capital: float
    mcr_coverage: float
    early_warnings: List[str]

# ==================== INTEGRATED PLATFORM ====================

class IntegratedPlatform:
    """Main platform orchestrating all engines"""
    
    def __init__(self):
        # Initialize all engines
        self.ifrs17_engine = IFRS17Engine()
        self.subledger_engine = SubledgerEngine()
        self.life_solvency = LifeSolvencyCalculator()
        self.nonlife_solvency = NonLifeSolvencyCalculator()
        self.solvency_reporting = SolvencyReportingEngine()
        self.core_ops = CoreInsuranceOperations()
        self.event_processor = EventProcessor(self.subledger_engine)
        
        # System state
        self.contract_groups: Dict[str, ContractGroup] = {}
        self.ifrs17_measurements: Dict[str, IFRS17Measurement] = {}
        self.solvency_calculations: Dict[str, Any] = {}
        
        logger.info("✅ INSURE360-GH Platform initialized with all modules")
    
    async def process_complete_business_cycle(self, customer_request: Dict[str, Any]) -> Dict[str, Any]:
        """Complete end-to-end insurance business process"""
        
        cycle_id = str(uuid.uuid4())
        logger.info(f"🚀 Starting complete business cycle {cycle_id}")
        
        try:
            # 1. Generate Quote
            quote_request = QuoteRequest(
                quote_id=str(uuid.uuid4()),
                product_id=customer_request.get("product_id", "MOTOR_COMP_001"),
                customer_id=customer_request.get("customer_id", "DEMO_CUSTOMER"),
                risk_characteristics=customer_request.get("risk_characteristics", {
                    "age": 35, "gender": "male", "location": "accra"
                }),
                sum_assured=Decimal(str(customer_request.get("sum_assured", 75000))),
                policy_term_months=12
            )
            
            # 2. Process Quote to Policy  
            policy_holder = PolicyHolder(
                customer_id=quote_request.customer_id,
                name=customer_request.get("customer_name", "Demo Customer"),
                id_number="GHA-123456789-1",
                id_type="Ghana Card", 
                phone="+233244567890",
                email="demo@insure360.gh",
                address="123 Independence Avenue, Accra",
                date_of_birth=date(1988, 5, 15),
                occupation="Professional",
                income_bracket="50000-100000"
            )
            
            policy_result = self.core_ops.process_quote_to_policy(quote_request, policy_holder)
            
            if policy_result["status"] != "success":
                return {"status": "failed", "reason": policy_result.get("reason")}
            
            policy = policy_result["policy"]
            
            # 3. IFRS17 Initial Recognition
            # Create contract for IFRS17
            contract = Contract(
                id=str(uuid.uuid4()),
                policy_id=policy.policy_id,
                inception_date=policy.inception_date,
                expiry_date=policy.expiry_date,
                inception_year=policy.inception_date.year,
                risk_type="motor_comprehensive",
                line_of_business="motor",
                expected_loss_ratio=0.65,
                coverage_units_initial=Decimal('12'),
                coverage_units_remaining=Decimal('12'),
                premium_amount=policy.annual_premium,
                sum_assured=policy.sum_assured
            )
            
            # Group contracts
            contract_groups = self.ifrs17_engine.group_contracts([contract])
            if contract_groups:
                group = contract_groups[0]
                self.contract_groups[group.id] = group
                
                # Measure IFRS17
                curve = create_sample_discount_curve()
                ra_params = create_sample_ra_params()
                
                # Create sample cashflows
                from app.ifrs17_engine import Cashflow, CashflowType
                cashflows = [
                    Cashflow(
                        id=str(uuid.uuid4()),
                        contract_id=contract.id,
                        group_id=group.id,
                        cf_date=policy.inception_date,
                        cf_type=CashflowType.PREMIUM,
                        amount=policy.annual_premium
                    ),
                    Cashflow(
                        id=str(uuid.uuid4()),
                        contract_id=contract.id, 
                        group_id=group.id,
                        cf_date=policy.inception_date + timedelta(days=180),
                        cf_type=CashflowType.CLAIMS,
                        amount=-policy.annual_premium * Decimal('0.6')
                    )
                ]
                
                measurement = self.ifrs17_engine.measure_gmm(
                    group, cashflows, curve, ra_params, date.today()
                )
                
                self.ifrs17_measurements[measurement.id] = measurement
                
                # 4. Post to Subledger
                journal_entry = self.event_processor.process_initial_recognition(measurement)
                self.subledger_engine.approve_journal_entry(journal_entry.je_id, "system")
                self.subledger_engine.post_journal_entry(journal_entry.je_id)
                
                # 5. Update Solvency
                solvency_data = create_sample_nonlife_data()
                solvency_data.gross_premiums_written += policy.annual_premium
                solvency_data.net_premiums_written += policy.annual_premium * Decimal('0.7')
                
                solvency_calc = self.nonlife_solvency.calculate_solvency(solvency_data, "DEMO_INSURER")
                self.solvency_calculations[policy.policy_id] = solvency_calc
                
                return {
                    "status": "success",
                    "cycle_id": cycle_id,
                    "quote": {
                        "quote_id": quote_request.quote_id,
                        "gross_premium": float(policy_result["quote"].gross_premium),
                        "total_premium": float(policy_result["quote"].total_premium),
                        "underwriting_decision": policy_result["quote"].underwriting_decision.value
                    },
                    "policy": {
                        "policy_id": policy.policy_id,
                        "policy_number": policy.policy_number,
                        "status": policy.status.value,
                        "sum_assured": float(policy.sum_assured),
                        "annual_premium": float(policy.annual_premium)
                    },
                    "ifrs17": {
                        "measurement_id": measurement.id,
                        "group_id": group.id,
                        "csm_balance": float(measurement.csm.closing_csm) if measurement.csm else 0,
                        "risk_adjustment": float(measurement.fulfilment_cashflows.risk_adjustment),
                        "insurance_liability": float(measurement.insurance_contract_liability)
                    },
                    "solvency": {
                        "solvency_ratio": float(solvency_calc.solvency_ratio),
                        "status": solvency_calc.solvency_status.value,
                        "available_capital": float(solvency_calc.available_capital),
                        "required_capital": float(solvency_calc.required_capital)
                    },
                    "gl_posting": {
                        "journal_entry_id": journal_entry.je_id,
                        "journal_number": journal_entry.je_number,
                        "total_debit": float(journal_entry.total_debit),
                        "total_credit": float(journal_entry.total_credit),
                        "status": journal_entry.status.value
                    }
                }
            
            return {"status": "error", "reason": "Failed to create contract group"}
            
        except Exception as e:
            logger.error(f"❌ Business cycle {cycle_id} failed: {str(e)}")
            return {"status": "error", "reason": str(e)}
    
    async def process_claim_cycle(self, claim_request: Dict[str, Any]) -> Dict[str, Any]:
        """Complete claims processing cycle"""
        
        try:
            # Create FNOL
            fnol = ClaimNotification(
                notification_id=str(uuid.uuid4()),
                policy_id=claim_request.get("policy_id", "DEMO_POLICY"),
                loss_date=datetime.fromisoformat(claim_request.get("loss_date", datetime.now().isoformat())),
                notification_date=datetime.now(),
                loss_description=claim_request.get("description", "Motor vehicle accident"),
                estimated_loss_amount=Decimal(str(claim_request.get("estimated_amount", 15000))),
                loss_location=claim_request.get("location", "Accra"),
                reported_by=claim_request.get("reported_by", "Policy Holder"),
                contact_details={"phone": "+233244567890", "email": "demo@insure360.gh"}
            )
            
            # Process claim
            claim_result = self.core_ops.process_claim_end_to_end(fnol)
            claim = claim_result["claim"]
            
            # Update IFRS17 for claims
            if claim.current_reserve > 0:
                # In practice, would update contract group measurements
                pass
            
            return {
                "status": "success", 
                "claim": {
                    "claim_id": claim.claim_id,
                    "claim_number": claim.claim_number,
                    "status": claim.status.value,
                    "current_reserve": float(claim.current_reserve),
                    "fraud_score": claim.fraud_score,
                    "fraud_indicators": claim.fraud_indicators
                },
                "reinsurance_recovery": float(claim.reinsurance_recovery) if claim.reinsurance_recovery else 0
            }
            
        except Exception as e:
            logger.error(f"❌ Claims processing failed: {str(e)}")
            return {"status": "error", "reason": str(e)}

# ==================== GLOBAL PLATFORM INSTANCE ====================
platform = IntegratedPlatform()

# ==================== FASTAPI APP ====================

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 INSURE360-GH Integrated Platform starting...")
    logger.info("✅ All engines initialized and ready")
    yield
    logger.info("🛑 INSURE360-GH Platform shutting down...")

app = FastAPI(
    title="INSURE360-GH Integrated Platform",
    description="Complete insurance platform with IFRS17, NIC Solvency, and Core Operations",
    version="1.0.0", 
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include journal entries router for double-entry bookkeeping
app.include_router(journal_entries.router)

# ==================== ENDPOINTS ====================

@app.get("/", response_model=SystemStatus)
async def system_status():
    """Get system status and health"""
    return SystemStatus(
        platform="INSURE360-GH",
        version="1.0.0",
        status="operational",
        components={
            "ifrs17_engine": "✅ operational",
            "subledger_engine": "✅ operational", 
            "nic_solvency": "✅ operational",
            "core_operations": "✅ operational",
            "mobile_money": "✅ operational",
            "fraud_detection": "✅ operational"
        },
        timestamp=datetime.now()
    )

# ==================== COMPLETE BUSINESS CYCLE ====================

@app.post("/api/v1/business-cycle/complete")
async def complete_business_cycle(request: Dict[str, Any]):
    """Process complete insurance business cycle"""
    result = await platform.process_complete_business_cycle(request)
    return result

@app.post("/api/v1/claims-cycle/complete") 
async def complete_claims_cycle(request: Dict[str, Any]):
    """Process complete claims cycle"""
    result = await platform.process_claim_cycle(request)
    return result

# ==================== INDIVIDUAL MODULE ENDPOINTS ====================

# Quote Generation
@app.post("/api/v1/quotes/generate", response_model=QuoteResponse)
async def generate_quote(request: Dict[str, Any]):
    """Generate insurance quote"""
    try:
        quote_request = QuoteRequest(
            quote_id=str(uuid.uuid4()),
            product_id=request.get("product_id", "MOTOR_COMP_001"),
            customer_id=request.get("customer_id", "DEMO_CUSTOMER"),
            risk_characteristics=request.get("risk_characteristics", {}),
            sum_assured=Decimal(str(request.get("sum_assured", 50000))),
            policy_term_months=request.get("policy_term_months", 12)
        )
        
        quote = platform.core_ops.product_factory.get_quote(quote_request)
        quote = platform.core_ops.underwriting_engine.make_underwriting_decision(quote)
        
        return QuoteResponse(
            quote_id=quote.quote_id,
            gross_premium=float(quote.gross_premium),
            net_premium=float(quote.net_premium), 
            total_premium=float(quote.total_premium),
            underwriting_decision=quote.underwriting_decision.value,
            risk_score=quote.risk_score.overall_score if quote.risk_score else None,
            valid_until=quote.quote_request.valid_until
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# IFRS17 Measurements
@app.post("/api/v1/ifrs17/measure")
async def measure_ifrs17(request: Dict[str, Any]):
    """Run IFRS17 measurement"""
    try:
        # Create sample motor portfolio
        contracts = create_motor_portfolio(int(request.get("contract_count", 10)))
        groups = platform.ifrs17_engine.group_contracts(contracts)
        
        results = []
        curve = create_sample_discount_curve()
        ra_params = create_sample_ra_params()
        
        for group in groups[:1]:  # Process first group for demo
            # Create sample cashflows
            from app.ifrs17_engine import Cashflow, CashflowType
            cashflows = [
                Cashflow(
                    id=str(uuid.uuid4()),
                    contract_id=c.id,
                    group_id=group.id,
                    cf_date=c.inception_date + timedelta(days=90),
                    cf_type=CashflowType.CLAIMS,
                    amount=-c.premium_amount * Decimal('0.6')
                )
                for c in group.contracts[:5]
            ]
            
            measurement = platform.ifrs17_engine.measure_gmm(
                group, cashflows, curve, ra_params, date.today()
            )
            
            platform.ifrs17_measurements[measurement.id] = measurement
            
            results.append({
                "measurement_id": measurement.id,
                "group_id": group.id,
                "contract_count": len(group.contracts),
                "csm_balance": float(measurement.csm.closing_csm) if measurement.csm else 0,
                "risk_adjustment": float(measurement.fulfilment_cashflows.risk_adjustment),
                "insurance_liability": float(measurement.insurance_contract_liability),
                "ifrs17_model": measurement.ifrs17_model.value
            })
        
        return {"status": "success", "measurements": results}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Solvency Calculations
@app.post("/api/v1/solvency/calculate", response_model=SolvencyResponse)
async def calculate_solvency(request: Dict[str, Any]):
    """Calculate solvency ratios"""
    try:
        insurance_type = request.get("insurance_type", "non_life")
        
        if insurance_type == "life":
            solvency_data = create_sample_life_data()
            # Update with request data if provided
            if "gross_premiums_written" in request:
                solvency_data.gross_premiums_written = Decimal(str(request["gross_premiums_written"]))
                
            calculation = platform.life_solvency.calculate_solvency(solvency_data, "DEMO_LIFE_INSURER")
        else:
            solvency_data = create_sample_nonlife_data()
            # Update with request data if provided
            if "gross_premiums_written" in request:
                solvency_data.gross_premiums_written = Decimal(str(request["gross_premiums_written"]))
                
            calculation = platform.nonlife_solvency.calculate_solvency(solvency_data, "DEMO_NONLIFE_INSURER")
        
        platform.solvency_calculations[calculation.insurer_id] = calculation
        
        return SolvencyResponse(
            solvency_ratio=float(calculation.solvency_ratio),
            status=calculation.solvency_status.value,
            available_capital=float(calculation.available_capital),
            required_capital=float(calculation.required_capital),
            mcr_coverage=float((calculation.available_capital / calculation.mcr) * 100),
            early_warnings=calculation.early_warnings
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Claims Processing
@app.post("/api/v1/claims/report", response_model=ClaimResponse)
async def report_claim(request: Dict[str, Any]):
    """Report new claim (FNOL)"""
    try:
        fnol = ClaimNotification(
            notification_id=str(uuid.uuid4()),
            policy_id=request.get("policy_id", "DEMO_POLICY"),
            loss_date=datetime.now(),
            notification_date=datetime.now(),
            loss_description=request.get("description", "Loss reported"),
            estimated_loss_amount=Decimal(str(request.get("estimated_amount", 10000))),
            loss_location=request.get("location", "Ghana"),
            reported_by=request.get("reported_by", "Policy Holder"),
            contact_details=request.get("contact_details", {})
        )
        
        claim = platform.core_ops.claims_engine.report_claim(fnol)
        
        return ClaimResponse(
            claim_id=claim.claim_id,
            claim_number=claim.claim_number,
            status=claim.status.value,
            current_reserve=float(claim.current_reserve),
            fraud_score=claim.fraud_score,
            reinsurance_recovery=float(claim.reinsurance_recovery)
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# GL and Subledger
@app.get("/api/v1/subledger/trial-balance")
async def get_trial_balance():
    """Generate trial balance"""
    try:
        trial_balance = platform.subledger_engine.generate_trial_balance(date.today())
        
        return {
            "status": "success",
            "as_of_date": date.today().isoformat(),
            "trial_balance": [
                {
                    "account_code": tb.account_code,
                    "account_name": tb.account_name,
                    "account_type": tb.account_type.value,
                    "opening_balance": float(tb.opening_balance),
                    "period_debits": float(tb.period_debits),
                    "period_credits": float(tb.period_credits),
                    "closing_balance": float(tb.closing_balance)
                }
                for tb in trial_balance
            ],
            "total_debits": sum(float(tb.period_debits) for tb in trial_balance),
            "total_credits": sum(float(tb.period_credits) for tb in trial_balance)
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/v1/subledger/journal-entries")
async def get_journal_entries():
    """Get recent journal entries"""
    try:
        entries = []
        for je in platform.subledger_engine.journal_entries.values():
            entries.append({
                "je_id": je.je_id,
                "je_number": je.je_number,
                "je_date": je.je_date.isoformat(),
                "je_type": je.je_type.value,
                "description": je.description,
                "total_debit": float(je.total_debit),
                "total_credit": float(je.total_credit),
                "status": je.status.value,
                "line_count": len(je.lines)
            })
        
        return {"status": "success", "journal_entries": entries}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Mobile Money Payment Simulation
@app.post("/api/v1/payments/mobile-money")
async def process_mobile_money_payment(request: Dict[str, Any]):
    """Process mobile money payment"""
    try:
        from app.core_insurance_ops import PaymentMethod
        
        policy_id = request.get("policy_id", "DEMO_POLICY")
        amount = Decimal(str(request.get("amount", 1000)))
        provider = PaymentMethod(request.get("provider", "mtn_momo"))
        customer_phone = request.get("phone", "+233244567890")
        
        transaction = platform.core_ops.billing_engine.process_mobile_money_payment(
            policy_id, amount, provider, customer_phone
        )
        
        return {
            "status": "success",
            "transaction_id": transaction.transaction_id,
            "provider": transaction.provider.value,
            "amount": float(transaction.amount),
            "reference_number": transaction.reference_number,
            "status": transaction.status,
            "provider_transaction_id": transaction.provider_transaction_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Comprehensive Dashboard Data
@app.get("/api/v1/dashboard/comprehensive")
async def get_comprehensive_dashboard():
    """Get comprehensive dashboard data"""
    try:
        # Calculate summary statistics
        total_policies = len(platform.core_ops.policy_admin.policies)
        total_claims = len(platform.core_ops.claims_engine.claims)
        total_premium = sum(float(p.annual_premium) for p in platform.core_ops.policy_admin.policies.values())
        
        # IFRS17 summary
        total_csm = sum(
            float(m.csm.closing_csm) if m.csm else 0 
            for m in platform.ifrs17_measurements.values()
        )
        total_risk_adjustment = sum(
            float(m.fulfilment_cashflows.risk_adjustment)
            for m in platform.ifrs17_measurements.values()
        )
        
        # Latest solvency
        latest_solvency = None
        if platform.solvency_calculations:
            latest_key = list(platform.solvency_calculations.keys())[-1]
            latest_solvency = platform.solvency_calculations[latest_key]
        
        return {
            "status": "success",
            "summary": {
                "total_policies": total_policies,
                "total_claims": total_claims, 
                "total_premium_ghs": total_premium,
                "active_contract_groups": len(platform.contract_groups),
                "ifrs17_measurements": len(platform.ifrs17_measurements)
            },
            "ifrs17": {
                "total_csm_balance": total_csm,
                "total_risk_adjustment": total_risk_adjustment,
                "insurance_revenue_ytd": total_csm * 0.25  # Simplified quarterly release
            },
            "solvency": {
                "solvency_ratio": float(latest_solvency.solvency_ratio) if latest_solvency else 150.0,
                "status": latest_solvency.solvency_status.value if latest_solvency else "adequately_capitalized",
                "available_capital": float(latest_solvency.available_capital) if latest_solvency else 25000000,
                "required_capital": float(latest_solvency.required_capital) if latest_solvency else 18000000
            },
            "operational": {
                "quotes_today": 45,
                "policies_bound_today": 12,
                "claims_reported_today": 8,
                "claims_settled_today": 5,
                "fraud_alerts": 2,
                "system_uptime": "99.8%"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)