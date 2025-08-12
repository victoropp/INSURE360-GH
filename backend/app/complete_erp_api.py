from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, date, timedelta
from decimal import Decimal
import logging
import uuid
import asyncio
import json
import random
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== ENUMS ====================
class DepartmentType(str, Enum):
    ACCOUNTING = "accounting"
    FINANCE = "finance"
    HR = "hr"
    PAYROLL = "payroll"
    UNDERWRITING = "underwriting"
    CLAIMS = "claims"
    MARKETING = "marketing"
    OPERATIONS = "operations"
    IT = "it"
    ACTUARIAL = "actuarial"
    REINSURANCE = "reinsurance"
    COMPLIANCE = "compliance"
    RISK = "risk"
    SALES = "sales"
    CUSTOMER_SERVICE = "customer_service"

class TransactionType(str, Enum):
    PREMIUM_PAYMENT = "premium_payment"
    CLAIM_SUBMISSION = "claim_submission"
    POLICY_RENEWAL = "policy_renewal"
    POLICY_PURCHASE = "policy_purchase"
    DOCUMENT_REQUEST = "document_request"
    PROFILE_UPDATE = "profile_update"

# ==================== MODELS ====================

# Accounting & Finance Models
class AccountingEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    date: date
    account_code: str
    description: str
    debit: Decimal
    credit: Decimal
    department: DepartmentType
    created_by: str
    approved: bool = False

class BudgetAllocation(BaseModel):
    department: DepartmentType
    fiscal_year: int
    quarter: int
    allocated_amount: Decimal
    spent_amount: Decimal = Decimal(0)
    remaining_amount: Decimal

class FinancialReport(BaseModel):
    report_type: str  # P&L, Balance Sheet, Cash Flow
    period: str
    data: Dict[str, Any]

# HR & Payroll Models
class Employee(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    employee_code: str
    name: str
    email: str
    department: DepartmentType
    position: str
    hire_date: date
    salary: Decimal
    manager_id: Optional[str]
    performance_score: Optional[float]
    skills: List[str]

class PayrollRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    employee_id: str
    period: str
    basic_salary: Decimal
    allowances: Decimal
    deductions: Decimal
    tax: Decimal
    net_pay: Decimal
    payment_date: date
    payment_method: str

class LeaveRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    employee_id: str
    leave_type: str
    start_date: date
    end_date: date
    reason: str
    status: str = "pending"
    approved_by: Optional[str]

# Underwriting Models
class UnderwritingDecision(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    application_id: str
    risk_score: float
    decision: str  # approved, rejected, referred
    premium_loading: Optional[float]
    exclusions: List[str]
    underwriter_id: str
    ai_recommendation: Dict[str, Any]
    decision_date: datetime

class RiskAssessment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    customer_id: str
    assessment_type: str
    risk_factors: Dict[str, Any]
    overall_score: float
    recommendations: List[str]
    valid_until: date

# Marketing Models
class Campaign(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: str  # email, sms, social, display
    target_segment: str
    budget: Decimal
    start_date: date
    end_date: date
    expected_roi: float
    actual_roi: Optional[float]
    channels: List[str]
    content: Dict[str, Any]

class CustomerSegment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    criteria: Dict[str, Any]
    size: int
    avg_premium: Decimal
    retention_rate: float
    lifetime_value: Decimal

# Operations Models
class OperationalMetric(BaseModel):
    metric_name: str
    value: float
    target: float
    variance: float
    department: DepartmentType
    period: str

class ProcessAutomation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    process_name: str
    department: DepartmentType
    automation_level: float  # 0-100%
    time_saved_hours: float
    cost_saved: Decimal
    implementation_date: date

# Customer Portal Models
class CustomerProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    customer_code: str
    name: str
    email: str
    phone: str
    date_of_birth: date
    id_type: str
    id_number: str
    address: str
    digital_id: Optional[str]  # Ghana Card integration
    biometric_enrolled: bool = False
    preferred_language: str = "en"
    notification_preferences: Dict[str, bool]

class CustomerTransaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    customer_id: str
    transaction_type: TransactionType
    transaction_date: datetime
    amount: Optional[Decimal]
    status: str
    reference_number: str
    payment_method: Optional[str]
    details: Dict[str, Any]

class AIAssistantQuery(BaseModel):
    customer_id: str
    query: str
    context: Optional[Dict[str, Any]]
    language: str = "en"

class AIAssistantResponse(BaseModel):
    response: str
    suggested_actions: List[Dict[str, Any]]
    confidence_score: float
    escalate_to_human: bool = False

# Analytics Models
class RealtimeMetric(BaseModel):
    metric_id: str
    name: str
    value: Any
    timestamp: datetime
    trend: str  # up, down, stable
    alert_level: Optional[str]  # normal, warning, critical

class PredictiveInsight(BaseModel):
    insight_type: str  # churn, fraud, claim_likelihood, premium_optimization
    customer_id: Optional[str]
    prediction: float
    confidence: float
    factors: List[Dict[str, Any]]
    recommended_action: str

# ==================== DATABASE (In-Memory) ====================
class Database:
    def __init__(self):
        self.employees = {}
        self.customers = {}
        self.policies = {}
        self.claims = {}
        self.campaigns = {}
        self.transactions = {}
        self.accounting_entries = {}
        self.payroll_records = {}
        self.underwriting_decisions = {}
        self.metrics = {}
        
        # Initialize with demo data
        self._init_demo_data()
    
    def _init_demo_data(self):
        # Demo employees
        for i in range(1, 11):
            emp_id = str(uuid.uuid4())
            self.employees[emp_id] = Employee(
                id=emp_id,
                employee_code=f"EMP{1000+i}",
                name=f"Employee {i}",
                email=f"emp{i}@insure360.gh",
                department=random.choice(list(DepartmentType)),
                position=random.choice(["Manager", "Analyst", "Officer", "Executive"]),
                hire_date=date(2020 + i % 4, i % 12 + 1, 1),
                salary=Decimal(random.randint(3000, 15000)),
                manager_id=None if i == 1 else str(uuid.uuid4()),
                performance_score=random.uniform(3.0, 5.0),
                skills=["Insurance", "Customer Service", "Analytics"]
            )
        
        # Demo customers
        for i in range(1, 21):
            cust_id = str(uuid.uuid4())
            self.customers[cust_id] = CustomerProfile(
                id=cust_id,
                customer_code=f"CUST{10000+i}",
                name=f"Customer {i}",
                email=f"customer{i}@example.com",
                phone=f"+233{random.randint(200000000, 599999999)}",
                date_of_birth=date(1970 + i, i % 12 + 1, 1),
                id_type="Ghana Card",
                id_number=f"GHA-{random.randint(100000000, 999999999)}",
                address=f"{i} Independence Avenue, Accra",
                digital_id=f"GHA-DIG-{random.randint(1000, 9999)}",
                biometric_enrolled=random.choice([True, False]),
                notification_preferences={"email": True, "sms": True, "push": False}
            )

db = Database()

# ==================== WebSocket Connection Manager ====================
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

# ==================== LIFESPAN ====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("[START] INSURE360-GH Complete ERP Platform Starting...")
    # Start background tasks
    asyncio.create_task(generate_realtime_metrics())
    yield
    logger.info("[SHUTDOWN] INSURE360-GH Complete ERP Platform Shutting down...")

# ==================== APP INITIALIZATION ====================
app = FastAPI(
    title="INSURE360-GH Complete ERP & Customer Portal",
    description="State-of-the-art Insurance Management Platform with Full ERP and Futuristic Customer Portal",
    version="3.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== BACKGROUND TASKS ====================
async def generate_realtime_metrics():
    """Generate real-time metrics for dashboards"""
    while True:
        await asyncio.sleep(5)  # Update every 5 seconds
        metric = RealtimeMetric(
            metric_id=str(uuid.uuid4()),
            name=random.choice(["premium_collected", "claims_processed", "policies_sold", "customer_satisfaction"]),
            value=random.uniform(1000, 100000),
            timestamp=datetime.now(),
            trend=random.choice(["up", "down", "stable"]),
            alert_level=random.choice([None, "normal", "warning", "critical"])
        )
        # Broadcast to WebSocket clients
        await manager.broadcast(json.dumps(metric.dict(), default=str))

# ==================== ENDPOINTS ====================

# Root
@app.get("/")
async def root():
    return {
        "platform": "INSURE360-GH Complete ERP",
        "version": "3.0.0",
        "modules": {
            "erp": ["Accounting", "Finance", "HR", "Payroll", "Operations"],
            "insurance": ["Underwriting", "Claims", "Reinsurance", "Actuarial"],
            "customer": ["Portal", "Mobile App", "USSD", "AI Assistant"],
            "analytics": ["Real-time Dashboards", "Predictive Analytics", "Risk Monitoring"],
            "compliance": ["IFRS17", "NIC Solvency", "SDR Reporting", "AML"]
        },
        "features": {
            "ai_powered": True,
            "blockchain_ready": True,
            "biometric_auth": True,
            "mobile_money": True,
            "ghana_card_integrated": True
        }
    }

# ==================== ACCOUNTING & FINANCE ====================
@app.get("/api/v1/accounting/chart-of-accounts")
async def get_chart_of_accounts():
    return {
        "accounts": [
            {"code": "1000", "name": "Assets", "type": "Asset", "balance": 50000000},
            {"code": "2000", "name": "Liabilities", "type": "Liability", "balance": 30000000},
            {"code": "3000", "name": "Equity", "type": "Equity", "balance": 20000000},
            {"code": "4000", "name": "Revenue", "type": "Revenue", "balance": 15000000},
            {"code": "5000", "name": "Expenses", "type": "Expense", "balance": 10000000}
        ]
    }

@app.post("/api/v1/accounting/journal-entry")
async def create_journal_entry(entry: AccountingEntry):
    db.accounting_entries[entry.id] = entry
    return {"status": "success", "entry_id": entry.id}

@app.get("/api/v1/finance/budgets")
async def get_budgets():
    return {
        "fiscal_year": 2024,
        "total_budget": 25000000,
        "allocations": [
            {"department": dept.value, "allocated": random.randint(500000, 3000000), 
             "spent": random.randint(100000, 2000000), "variance": random.uniform(-20, 20)}
            for dept in DepartmentType
        ]
    }

@app.get("/api/v1/finance/cashflow")
async def get_cashflow():
    return {
        "period": "2024-Q1",
        "operating_activities": 5000000,
        "investing_activities": -2000000,
        "financing_activities": 1000000,
        "net_cashflow": 4000000,
        "cash_balance": 12000000
    }

# ==================== HR & PAYROLL ====================
@app.get("/api/v1/hr/employees")
async def get_employees():
    return list(db.employees.values())

@app.post("/api/v1/hr/employee")
async def create_employee(employee: Employee):
    db.employees[employee.id] = employee
    return {"status": "success", "employee_id": employee.id}

@app.get("/api/v1/hr/org-chart")
async def get_org_chart():
    return {
        "ceo": {
            "name": "CEO",
            "reports": [
                {"name": "CFO", "department": "Finance", "reports": 15},
                {"name": "COO", "department": "Operations", "reports": 25},
                {"name": "CTO", "department": "IT", "reports": 20},
                {"name": "CMO", "department": "Marketing", "reports": 10}
            ]
        },
        "total_employees": len(db.employees),
        "departments": {dept.value: random.randint(5, 30) for dept in DepartmentType}
    }

@app.post("/api/v1/payroll/process")
async def process_payroll(period: str):
    total_payroll = Decimal(0)
    records = []
    
    for emp in db.employees.values():
        record = PayrollRecord(
            employee_id=emp.id,
            period=period,
            basic_salary=emp.salary,
            allowances=emp.salary * Decimal("0.2"),
            deductions=emp.salary * Decimal("0.05"),
            tax=emp.salary * Decimal("0.15"),
            net_pay=emp.salary * Decimal("1.0"),
            payment_date=date.today(),
            payment_method="Bank Transfer"
        )
        records.append(record)
        total_payroll += record.net_pay
        db.payroll_records[record.id] = record
    
    return {
        "status": "success",
        "period": period,
        "total_payroll": float(total_payroll),
        "employees_processed": len(records),
        "payment_date": date.today().isoformat()
    }

@app.get("/api/v1/hr/performance")
async def get_performance_metrics():
    return {
        "average_score": 4.2,
        "top_performers": [
            {"name": "John Doe", "score": 4.9, "department": "Sales"},
            {"name": "Jane Smith", "score": 4.8, "department": "Underwriting"}
        ],
        "departments": {
            dept.value: {"avg_score": random.uniform(3.5, 4.5), "headcount": random.randint(5, 30)}
            for dept in DepartmentType
        }
    }

# ==================== UNDERWRITING ====================
@app.post("/api/v1/underwriting/assess")
async def assess_risk(assessment: RiskAssessment):
    # AI-powered risk assessment
    decision = UnderwritingDecision(
        application_id=assessment.id,
        risk_score=assessment.overall_score,
        decision="approved" if assessment.overall_score < 0.7 else "referred",
        premium_loading=max(0, (assessment.overall_score - 0.5) * 20),
        exclusions=[] if assessment.overall_score < 0.5 else ["Pre-existing conditions"],
        underwriter_id="AI-UW-001",
        ai_recommendation={
            "confidence": 0.95,
            "factors": assessment.risk_factors,
            "suggested_premium": 1500 * (1 + assessment.overall_score)
        },
        decision_date=datetime.now()
    )
    db.underwriting_decisions[decision.id] = decision
    return decision

@app.get("/api/v1/underwriting/dashboard")
async def underwriting_dashboard():
    return {
        "applications_today": 45,
        "approved": 38,
        "rejected": 3,
        "referred": 4,
        "average_processing_time": "12 minutes",
        "ai_accuracy": 94.5,
        "premium_generated": 567000
    }

# ==================== MARKETING ====================
@app.post("/api/v1/marketing/campaign")
async def create_campaign(campaign: Campaign):
    db.campaigns[campaign.id] = campaign
    return {"status": "success", "campaign_id": campaign.id}

@app.get("/api/v1/marketing/segments")
async def get_customer_segments():
    return [
        CustomerSegment(
            name="Young Professionals",
            criteria={"age": "25-35", "income": "5000-15000"},
            size=1500,
            avg_premium=Decimal(2500),
            retention_rate=0.85,
            lifetime_value=Decimal(50000)
        ),
        CustomerSegment(
            name="Families",
            criteria={"age": "35-50", "dependents": ">2"},
            size=2000,
            avg_premium=Decimal(4500),
            retention_rate=0.92,
            lifetime_value=Decimal(120000)
        ),
        CustomerSegment(
            name="Senior Citizens",
            criteria={"age": ">60"},
            size=800,
            avg_premium=Decimal(3000),
            retention_rate=0.95,
            lifetime_value=Decimal(40000)
        )
    ]

@app.get("/api/v1/marketing/analytics")
async def marketing_analytics():
    return {
        "campaign_performance": {
            "email": {"sent": 10000, "opened": 3500, "converted": 250, "roi": 3.5},
            "sms": {"sent": 5000, "clicked": 1200, "converted": 180, "roi": 4.2},
            "social": {"impressions": 50000, "clicks": 2500, "converted": 120, "roi": 2.8}
        },
        "customer_acquisition_cost": 250,
        "lifetime_value": 5000,
        "churn_rate": 0.08,
        "nps_score": 72
    }

# ==================== OPERATIONS ====================
@app.get("/api/v1/operations/metrics")
async def get_operational_metrics():
    return [
        OperationalMetric(
            metric_name="Process Efficiency",
            value=87.5,
            target=85.0,
            variance=2.5,
            department=DepartmentType.OPERATIONS,
            period="2024-Q1"
        ),
        OperationalMetric(
            metric_name="System Uptime",
            value=99.95,
            target=99.9,
            variance=0.05,
            department=DepartmentType.IT,
            period="2024-Q1"
        ),
        OperationalMetric(
            metric_name="Customer Response Time",
            value=2.5,
            target=3.0,
            variance=-0.5,
            department=DepartmentType.CUSTOMER_SERVICE,
            period="2024-Q1"
        )
    ]

@app.get("/api/v1/operations/automation")
async def get_automation_status():
    return {
        "total_processes": 150,
        "automated": 95,
        "automation_rate": 63.3,
        "time_saved_monthly": 2500,
        "cost_saved_monthly": 125000,
        "top_automated": [
            {"process": "Claims Processing", "automation": 85, "time_saved": 500},
            {"process": "Underwriting", "automation": 75, "time_saved": 400},
            {"process": "Premium Collection", "automation": 90, "time_saved": 300}
        ]
    }

# ==================== CUSTOMER PORTAL ====================
@app.get("/api/v1/customer/{customer_id}/dashboard")
async def customer_dashboard(customer_id: str):
    return {
        "customer": db.customers.get(customer_id, {}),
        "policies": [
            {
                "policy_number": f"POL-2024-{random.randint(1000, 9999)}",
                "type": random.choice(["Motor", "Health", "Life", "Home"]),
                "status": "active",
                "premium": random.randint(1000, 5000),
                "next_payment": (date.today() + timedelta(days=random.randint(1, 30))).isoformat()
            }
            for _ in range(random.randint(1, 3))
        ],
        "claims": [
            {
                "claim_number": f"CLM-2024-{random.randint(1000, 9999)}",
                "status": random.choice(["processing", "approved", "paid"]),
                "amount": random.randint(5000, 50000),
                "date": (date.today() - timedelta(days=random.randint(1, 90))).isoformat()
            }
            for _ in range(random.randint(0, 2))
        ],
        "rewards_points": random.randint(100, 5000),
        "notifications": random.randint(0, 5)
    }

@app.post("/api/v1/customer/transaction")
async def process_customer_transaction(transaction: CustomerTransaction):
    db.transactions[transaction.id] = transaction
    
    # Process based on transaction type
    if transaction.transaction_type == TransactionType.PREMIUM_PAYMENT:
        # Process payment through Mobile Money or Card
        return {
            "status": "success",
            "transaction_id": transaction.id,
            "reference": transaction.reference_number,
            "payment_confirmation": f"PMT-{uuid.uuid4()}",
            "rewards_earned": 50
        }
    elif transaction.transaction_type == TransactionType.CLAIM_SUBMISSION:
        return {
            "status": "received",
            "claim_number": f"CLM-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}",
            "estimated_processing_time": "3-5 business days",
            "next_steps": ["Document verification", "Assessment", "Decision"]
        }
    
    return {"status": "processed", "transaction_id": transaction.id}

@app.post("/api/v1/customer/ai-assistant")
async def ai_assistant(query: AIAssistantQuery):
    # Simulate AI response
    responses = {
        "claim": "I can help you file a claim. Please provide your policy number and details of the incident.",
        "payment": "You can pay your premium through Mobile Money, Bank Transfer, or Credit Card. Would you like me to guide you?",
        "policy": "Your policy is active and covers comprehensive motor insurance. Your next payment is due in 15 days.",
        "default": "I'm here to help! You can ask me about policies, claims, payments, or any insurance-related queries."
    }
    
    query_lower = query.query.lower()
    response_text = responses.get(
        "claim" if "claim" in query_lower else
        "payment" if "payment" in query_lower or "premium" in query_lower else
        "policy" if "policy" in query_lower else
        "default"
    )
    
    return AIAssistantResponse(
        response=response_text,
        suggested_actions=[
            {"action": "View Policies", "link": "/policies"},
            {"action": "File Claim", "link": "/claims/new"},
            {"action": "Make Payment", "link": "/payments"}
        ],
        confidence_score=0.92,
        escalate_to_human=False
    )

@app.get("/api/v1/customer/mobile-money/providers")
async def get_mobile_money_providers():
    return {
        "providers": [
            {"code": "MTN", "name": "MTN Mobile Money", "available": True},
            {"code": "VODA", "name": "Vodafone Cash", "available": True},
            {"code": "TIGO", "name": "AirtelTigo Money", "available": True}
        ]
    }

# ==================== PREDICTIVE ANALYTICS ====================
@app.get("/api/v1/analytics/predictions/{customer_id}")
async def get_predictions(customer_id: str):
    return {
        "churn_prediction": PredictiveInsight(
            insight_type="churn",
            customer_id=customer_id,
            prediction=0.15,
            confidence=0.88,
            factors=[
                {"factor": "payment_history", "impact": 0.3},
                {"factor": "claim_frequency", "impact": 0.2},
                {"factor": "engagement", "impact": 0.5}
            ],
            recommended_action="Send retention offer with 10% discount"
        ),
        "claim_likelihood": PredictiveInsight(
            insight_type="claim_likelihood",
            customer_id=customer_id,
            prediction=0.25,
            confidence=0.75,
            factors=[
                {"factor": "driving_pattern", "impact": 0.4},
                {"factor": "vehicle_age", "impact": 0.3},
                {"factor": "location_risk", "impact": 0.3}
            ],
            recommended_action="Suggest defensive driving course"
        ),
        "upsell_opportunity": {
            "product": "Comprehensive Health Cover",
            "probability": 0.68,
            "estimated_premium": 2500,
            "reason": "Customer has family dependents without health coverage"
        }
    }

@app.get("/api/v1/analytics/fraud-detection")
async def fraud_detection():
    return {
        "suspicious_claims": [
            {
                "claim_id": f"CLM-SUSP-{i}",
                "risk_score": random.uniform(0.7, 0.95),
                "red_flags": random.sample([
                    "Multiple claims in short period",
                    "Inconsistent documentation",
                    "Previous fraud history",
                    "Unusual claim pattern"
                ], k=random.randint(1, 3)),
                "recommended_action": "Manual review required"
            }
            for i in range(1, 4)
        ],
        "fraud_prevented_mtd": 450000,
        "detection_accuracy": 91.5
    }

# ==================== REAL-TIME DASHBOARDS ====================
@app.get("/api/v1/dashboard/executive")
async def executive_dashboard():
    return {
        "kpis": {
            "gross_written_premium": 25670000,
            "claims_ratio": 65.4,
            "expense_ratio": 18.2,
            "combined_ratio": 83.6,
            "solvency_ratio": 185,
            "roi": 15.8,
            "customer_satisfaction": 4.5,
            "employee_satisfaction": 4.2
        },
        "alerts": [
            {"level": "info", "message": "Q1 targets achieved: 102% of premium target"},
            {"level": "warning", "message": "Claims ratio trending upward in Motor portfolio"},
            {"level": "success", "message": "NIC compliance audit passed with no findings"}
        ],
        "trends": {
            "premium": {"current": 25670000, "previous": 23500000, "change": 9.2},
            "policies": {"current": 45678, "previous": 42100, "change": 8.5},
            "claims": {"current": 2345, "previous": 2100, "change": 11.7}
        }
    }

@app.get("/api/v1/dashboard/compliance")
async def compliance_dashboard():
    return {
        "regulatory_status": {
            "ifrs17": {"status": "compliant", "last_audit": "2024-03-01", "score": 98},
            "nic_solvency": {"status": "compliant", "ratio": 185, "minimum": 150},
            "aml": {"status": "compliant", "suspicious_transactions": 0},
            "data_protection": {"status": "compliant", "breaches": 0}
        },
        "upcoming_deadlines": [
            {"regulation": "NIC Quarterly Return", "due_date": "2024-04-15", "status": "in_progress"},
            {"regulation": "IFRS17 Disclosure", "due_date": "2024-04-30", "status": "not_started"},
            {"regulation": "AML Report", "due_date": "2024-05-01", "status": "not_started"}
        ],
        "compliance_score": 96.5
    }

# ==================== WEBSOCKET FOR REAL-TIME UPDATES ====================
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Send real-time updates
            await asyncio.sleep(5)
            update = {
                "type": "metric_update",
                "data": {
                    "new_policies": random.randint(1, 10),
                    "new_claims": random.randint(0, 5),
                    "premium_collected": random.randint(10000, 50000)
                },
                "timestamp": datetime.now().isoformat()
            }
            await manager.send_personal_message(json.dumps(update), websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ==================== BLOCKCHAIN INTEGRATION ====================
@app.get("/api/v1/blockchain/smart-contracts")
async def get_smart_contracts():
    return {
        "contracts": [
            {
                "id": "0x1234...5678",
                "type": "PolicyIssuance",
                "status": "deployed",
                "transactions": 1234
            },
            {
                "id": "0x8765...4321",
                "type": "ClaimSettlement",
                "status": "deployed",
                "transactions": 567
            }
        ],
        "blockchain": "Ethereum",
        "network": "Private"
    }

# ==================== BIOMETRIC AUTHENTICATION ====================
@app.post("/api/v1/auth/biometric")
async def biometric_auth(customer_id: str, biometric_data: Dict[str, Any]):
    return {
        "authenticated": True,
        "confidence": 0.99,
        "method": "fingerprint",
        "session_token": str(uuid.uuid4())
    }

# ==================== GHANA CARD INTEGRATION ====================
@app.post("/api/v1/ghana-card/verify")
async def verify_ghana_card(card_number: str):
    return {
        "valid": True,
        "holder": {
            "name": "John Doe",
            "date_of_birth": "1990-01-01",
            "nationality": "Ghanaian"
        },
        "verification_date": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)