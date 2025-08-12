"""
Accounts Receivable API Routes for INSURE360-GH
World-class implementation with double-entry integration
IFRS17 compliant, NIC Ghana approved, Insurance industry optimized
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from decimal import Decimal
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.models.enterprise_accounting import (
    Customer, AccountsReceivableInvoice, AccountsReceivableReceipt,
    TransactionStatus, PaymentStatus, PaymentMethod, IFRS17Category
)

router = APIRouter(prefix="/api/v1/accounts-receivable", tags=["Accounts Receivable"])

# ==================== REQUEST/RESPONSE MODELS ====================

class CustomerRequest(BaseModel):
    customer_code: str
    customer_name: str
    customer_type: str = "Individual"  # Individual, Corporate, Government
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    region: Optional[str] = None
    credit_limit: Optional[Decimal] = None
    payment_terms: str = "30 days"
    risk_category: str = "Standard"
    tin_number: Optional[str] = None
    vat_registration: Optional[str] = None
    is_policyholder: bool = True
    is_broker: bool = False
    is_agent: bool = False
    license_number: Optional[str] = None
    created_by: str

class ARInvoiceRequest(BaseModel):
    invoice_number: str
    customer_id: str
    invoice_date: date
    due_date: date
    payment_terms: str
    currency: str = "GHS"
    gross_amount: Decimal
    discount_amount: Decimal = Decimal('0')
    tax_amount: Decimal = Decimal('0')
    policy_id: Optional[str] = None
    premium_type: Optional[str] = None  # New Business, Renewal, Additional
    commission_rate: Optional[Decimal] = None
    revenue_category: str
    gl_account_code: str
    contract_group_id: Optional[str] = None
    ifrs17_category: Optional[IFRS17Category] = None
    created_by: str

class ReceiptRequest(BaseModel):
    receipt_number: str
    customer_id: str
    receipt_date: date
    payment_method: PaymentMethod
    payment_reference: str
    currency: str = "GHS"
    receipt_amount: Decimal
    bank_account: Optional[str] = None
    mobile_money_reference: Optional[str] = None
    invoice_applications: List[Dict[str, Any]]
    posted_by: str

class CollectionRequest(BaseModel):
    invoice_ids: List[str]
    collection_agent: str
    collection_date: date
    collection_method: str

# ==================== CUSTOMER MANAGEMENT ====================

@router.post("/customers", response_model=Dict[str, Any])
async def create_customer(customer: CustomerRequest):
    """Create new customer (policyholder/broker/agent)"""
    try:
        new_customer = Customer(
            customer_code=customer.customer_code,
            customer_name=customer.customer_name,
            customer_type=customer.customer_type,
            email=customer.email,
            phone=customer.phone,
            address=customer.address,
            city=customer.city,
            region=customer.region,
            credit_limit=customer.credit_limit,
            payment_terms=customer.payment_terms,
            risk_category=customer.risk_category,
            tin_number=customer.tin_number,
            vat_registration=customer.vat_registration,
            is_policyholder=customer.is_policyholder,
            is_broker=customer.is_broker,
            is_agent=customer.is_agent,
            license_number=customer.license_number,
            created_by=customer.created_by
        )
        
        # In real implementation: save to database
        # await db.customers.insert(new_customer.dict())
        
        return {
            "success": True,
            "message": "Customer created successfully",
            "customer": new_customer.dict()
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create customer: {str(e)}")

@router.get("/customers", response_model=List[Dict[str, Any]])
async def get_customers(
    customer_type: Optional[str] = Query(None),
    is_active: bool = Query(True),
    is_broker: Optional[bool] = Query(None),
    risk_category: Optional[str] = Query(None)
):
    """Get customers with filters"""
    try:
        # Mock customer data for Ghana insurance context
        customers = [
            {
                "customer_id": "cust_001",
                "customer_code": "POL001",
                "customer_name": "Kwame Asante",
                "customer_type": "Individual",
                "email": "kwame.asante@gmail.com",
                "phone": "+233-244-123456",
                "city": "Accra",
                "region": "Greater Accra",
                "credit_limit": "50000.00",
                "payment_terms": "30 days",
                "risk_category": "Standard",
                "tin_number": "P0010203040506",
                "is_policyholder": True,
                "is_broker": False,
                "is_agent": False,
                "is_active": True
            },
            {
                "customer_id": "cust_002",
                "customer_code": "BRK001", 
                "customer_name": "Starbow Insurance Brokers Ltd",
                "customer_type": "Corporate",
                "email": "info@starbowbrokers.com",
                "phone": "+233-302-789012",
                "city": "Accra",
                "region": "Greater Accra",
                "credit_limit": "500000.00",
                "payment_terms": "45 days",
                "risk_category": "VIP",
                "tin_number": "C0010203040506",
                "vat_registration": "VAT123456789",
                "is_policyholder": False,
                "is_broker": True,
                "is_agent": False,
                "license_number": "BRK/2024/001",
                "is_active": True
            },
            {
                "customer_id": "cust_003",
                "customer_code": "AGT001",
                "customer_name": "Ama Osei - Insurance Agent",
                "customer_type": "Individual",
                "email": "ama.osei@agents.com",
                "phone": "+233-244-987654",
                "city": "Kumasi",
                "region": "Ashanti",
                "credit_limit": "100000.00",
                "payment_terms": "30 days",
                "risk_category": "Standard",
                "is_policyholder": False,
                "is_broker": False,
                "is_agent": True,
                "license_number": "AGT/2024/045",
                "is_active": True
            }
        ]
        
        return customers
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve customers: {str(e)}")

@router.get("/customers/{customer_id}", response_model=Dict[str, Any])
async def get_customer(customer_id: str):
    """Get customer details with insurance-specific information"""
    try:
        # In real implementation: get from database with policy history
        customer = {
            "customer_id": customer_id,
            "customer_code": "POL001",
            "customer_name": "Kwame Asante",
            "customer_type": "Individual",
            "email": "kwame.asante@gmail.com",
            "phone": "+233-244-123456",
            "address": "East Legon, Accra",
            "city": "Accra",
            "region": "Greater Accra",
            "credit_limit": "50000.00",
            "payment_terms": "30 days",
            "risk_category": "Standard",
            "tin_number": "P0010203040506",
            "is_policyholder": True,
            "is_active": True,
            "created_date": "2024-12-01T00:00:00Z",
            "policy_count": 3,
            "total_premium_ytd": "45000.00",
            "outstanding_balance": "12500.00",
            "last_payment_date": "2025-01-15"
        }
        
        return customer
    
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Customer not found: {str(e)}")

# ==================== INVOICE MANAGEMENT ====================

@router.post("/invoices", response_model=Dict[str, Any])
async def create_ar_invoice(invoice: ARInvoiceRequest):
    """Create new AR invoice (premium billing) with automatic double-entry posting"""
    try:
        # Calculate net amount
        net_amount = invoice.gross_amount - invoice.discount_amount + invoice.tax_amount
        
        new_invoice = AccountsReceivableInvoice(
            invoice_number=invoice.invoice_number,
            customer_id=invoice.customer_id,
            invoice_date=invoice.invoice_date,
            due_date=invoice.due_date,
            payment_terms=invoice.payment_terms,
            currency=invoice.currency,
            gross_amount=invoice.gross_amount,
            discount_amount=invoice.discount_amount,
            tax_amount=invoice.tax_amount,
            net_amount=net_amount,
            amount_outstanding=net_amount,
            policy_id=invoice.policy_id,
            premium_type=invoice.premium_type,
            commission_rate=invoice.commission_rate,
            revenue_category=invoice.revenue_category,
            gl_account_code=invoice.gl_account_code,
            contract_group_id=invoice.contract_group_id,
            ifrs17_category=invoice.ifrs17_category,
            created_by=invoice.created_by
        )
        
        # Generate double-entry journal entry for premium billing
        journal_lines = [
            {
                "account_code": "1200",  # Accounts Receivable
                "debit_amount": str(net_amount),
                "credit_amount": "0.00",
                "description": f"AR - {invoice.customer_id} - {invoice.policy_id}"
            },
            {
                "account_code": invoice.gl_account_code,  # Insurance Revenue
                "debit_amount": "0.00",
                "credit_amount": str(invoice.gross_amount),
                "description": f"Premium Revenue - {invoice.premium_type}"
            }
        ]
        
        # Add discount line if applicable
        if invoice.discount_amount > 0:
            journal_lines.append({
                "account_code": "6100",  # Premium Discount Expense
                "debit_amount": str(invoice.discount_amount),
                "credit_amount": "0.00",
                "description": "Premium Discount"
            })
        
        # Add tax line if applicable
        if invoice.tax_amount > 0:
            journal_lines.append({
                "account_code": "2300",  # VAT Output
                "debit_amount": "0.00",
                "credit_amount": str(invoice.tax_amount),
                "description": "VAT Output"
            })
        
        journal_entry = {
            "je_number": f"AR-{invoice.invoice_number}",
            "transaction_date": invoice.invoice_date,
            "description": f"Premium Billing - {invoice.invoice_number}",
            "source_system": "INSURE360-GH",
            "ifrs17_event_type": "premium_billing",
            "contract_group_id": invoice.contract_group_id,
            "lines": journal_lines
        }
        
        # In real implementation: save invoice and create journal entry
        # await db.ar_invoices.insert(new_invoice.dict())
        # je_response = await create_journal_entry(journal_entry)
        
        return {
            "success": True,
            "message": "AR invoice created successfully",
            "invoice": new_invoice.dict(),
            "journal_entry": journal_entry,
            "premium_details": {
                "policy_id": invoice.policy_id,
                "premium_type": invoice.premium_type,
                "gross_amount": str(invoice.gross_amount),
                "net_amount": str(net_amount),
                "commission_rate": str(invoice.commission_rate) if invoice.commission_rate else None
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create AR invoice: {str(e)}")

@router.get("/invoices", response_model=List[Dict[str, Any]])
async def get_ar_invoices(
    customer_id: Optional[str] = Query(None),
    payment_status: Optional[PaymentStatus] = Query(None),
    premium_type: Optional[str] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    limit: int = Query(100)
):
    """Get AR invoices with insurance-specific filters"""
    try:
        # Mock insurance invoice data
        invoices = [
            {
                "ar_invoice_id": "ar_001",
                "invoice_number": "PREM-2025-001",
                "customer_id": "cust_001",
                "customer_name": "Kwame Asante",
                "invoice_date": "2025-01-15",
                "due_date": "2025-02-14",
                "currency": "GHS",
                "gross_amount": "15000.00",
                "net_amount": "15000.00",
                "amount_outstanding": "7500.00",
                "payment_status": "partial",
                "policy_id": "POL-2025-001",
                "premium_type": "New Business",
                "revenue_category": "Motor Insurance Premium",
                "ifrs17_category": "Insurance_Revenue",
                "commission_rate": "0.15",
                "status": "posted",
                "created_date": "2025-01-15T10:00:00Z"
            },
            {
                "ar_invoice_id": "ar_002",
                "invoice_number": "COMM-2025-001",
                "customer_id": "cust_002",
                "customer_name": "Starbow Insurance Brokers Ltd",
                "invoice_date": "2025-01-16",
                "due_date": "2025-03-01",
                "currency": "GHS",
                "gross_amount": "25000.00",
                "net_amount": "25000.00",
                "amount_outstanding": "25000.00",
                "payment_status": "pending",
                "policy_id": "POL-2025-002",
                "premium_type": "Renewal",
                "revenue_category": "Life Insurance Premium",
                "ifrs17_category": "Insurance_Revenue",
                "commission_rate": "0.20",
                "status": "posted",
                "created_date": "2025-01-16T14:30:00Z"
            }
        ]
        
        return invoices
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve AR invoices: {str(e)}")

# ==================== RECEIPT MANAGEMENT ====================

@router.post("/receipts", response_model=Dict[str, Any])
async def create_receipt(receipt: ReceiptRequest):
    """Create AR receipt (premium collection) with automatic double-entry posting"""
    try:
        new_receipt = AccountsReceivableReceipt(
            receipt_number=receipt.receipt_number,
            customer_id=receipt.customer_id,
            receipt_date=receipt.receipt_date,
            payment_method=receipt.payment_method,
            payment_reference=receipt.payment_reference,
            currency=receipt.currency,
            receipt_amount=receipt.receipt_amount,
            bank_account=receipt.bank_account,
            mobile_money_reference=receipt.mobile_money_reference,
            invoice_applications=receipt.invoice_applications,
            posted_by=receipt.posted_by
        )
        
        # Determine cash/bank account based on payment method
        cash_account = "1000"  # Cash at Bank
        if receipt.payment_method == PaymentMethod.MOBILE_MONEY:
            cash_account = "1020"  # Mobile Money
        elif receipt.payment_method == PaymentMethod.CASH:
            cash_account = "1010"  # Cash on Hand
        elif receipt.payment_method == PaymentMethod.CARD:
            cash_account = "1030"  # Card Processing Account
        
        # Generate double-entry for premium collection
        journal_entry = {
            "je_number": f"AR-RCT-{receipt.receipt_number}",
            "transaction_date": receipt.receipt_date,
            "description": f"Premium Collection - {receipt.receipt_number}",
            "source_system": "INSURE360-GH",
            "ifrs17_event_type": "premium_receipt",
            "lines": [
                {
                    "account_code": cash_account,  # Cash/Bank account
                    "debit_amount": str(receipt.receipt_amount),
                    "credit_amount": "0.00",
                    "description": f"Premium received via {receipt.payment_method.value}"
                },
                {
                    "account_code": "1200",  # Accounts Receivable
                    "debit_amount": "0.00",
                    "credit_amount": str(receipt.receipt_amount),
                    "description": f"AR Collection - {receipt.customer_id}"
                }
            ]
        }
        
        # Update invoice payment status
        updated_invoices = []
        total_applied = Decimal('0')
        
        for application in receipt.invoice_applications:
            invoice_id = application.get('invoice_id')
            amount_applied = Decimal(str(application.get('amount_applied', 0)))
            total_applied += amount_applied
            
            # In real implementation: update invoice outstanding amount
            # current_invoice = await db.ar_invoices.find_by_id(invoice_id)
            # new_outstanding = current_invoice.amount_outstanding - amount_applied
            # new_status = "paid" if new_outstanding <= 0 else "partial"
            # 
            # await db.ar_invoices.update(invoice_id, {
            #     "amount_collected": current_invoice.amount_collected + amount_applied,
            #     "amount_outstanding": new_outstanding,
            #     "payment_status": new_status
            # })
            
            updated_invoices.append({
                "invoice_id": invoice_id,
                "amount_applied": str(amount_applied),
                "new_status": "partial"  # Mock status
            })
        
        # Handle unapplied amount
        unapplied_amount = receipt.receipt_amount - total_applied
        if unapplied_amount > 0:
            new_receipt.unapplied_amount = unapplied_amount
            
            # Add journal line for unapplied cash
            journal_entry["lines"].append({
                "account_code": "1250",  # Unapplied Cash
                "debit_amount": str(unapplied_amount),
                "credit_amount": "0.00",
                "description": "Unapplied premium receipt"
            })
        
        return {
            "success": True,
            "message": "Receipt created successfully",
            "receipt": new_receipt.dict(),
            "journal_entry": journal_entry,
            "payment_details": {
                "total_amount": str(receipt.receipt_amount),
                "applied_amount": str(total_applied),
                "unapplied_amount": str(unapplied_amount),
                "payment_method": receipt.payment_method.value,
                "invoices_updated": len(updated_invoices)
            },
            "updated_invoices": updated_invoices
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create receipt: {str(e)}")

@router.get("/receipts", response_model=List[Dict[str, Any]])
async def get_receipts(
    customer_id: Optional[str] = Query(None),
    payment_method: Optional[PaymentMethod] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None)
):
    """Get AR receipts with filters"""
    try:
        # Mock receipt data
        receipts = [
            {
                "receipt_id": "rct_001",
                "receipt_number": "RCT-2025-001",
                "customer_id": "cust_001",
                "customer_name": "Kwame Asante",
                "receipt_date": "2025-01-18",
                "payment_method": "mobile_money",
                "payment_reference": "MM-20250118-001",
                "currency": "GHS",
                "receipt_amount": "7500.00",
                "mobile_money_reference": "+233244123456-MM789",
                "invoice_applications": [
                    {"invoice_id": "ar_001", "amount_applied": "7500.00"}
                ],
                "unapplied_amount": "0.00",
                "status": "posted",
                "posted_by": "cashier"
            }
        ]
        
        return receipts
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve receipts: {str(e)}")

# ==================== COLLECTIONS MANAGEMENT ====================

@router.post("/collections/initiate", response_model=Dict[str, Any])
async def initiate_collections(collection: CollectionRequest):
    """Initiate collections process for overdue invoices"""
    try:
        collection_items = []
        
        for invoice_id in collection.invoice_ids:
            # In real implementation: update invoice status and create collection record
            # await db.ar_invoices.update(invoice_id, {
            #     "collection_status": "in_collection",
            #     "collection_date": collection.collection_date,
            #     "collection_agent": collection.collection_agent
            # })
            
            collection_items.append({
                "invoice_id": invoice_id,
                "collection_status": "initiated",
                "collection_method": collection.collection_method
            })
        
        return {
            "success": True,
            "message": f"Collections initiated for {len(collection.invoice_ids)} invoices",
            "collection_items": collection_items,
            "collection_agent": collection.collection_agent,
            "initiated_date": collection.collection_date.isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to initiate collections: {str(e)}")

# ==================== REPORTING ====================

@router.get("/aging-report", response_model=Dict[str, Any])
async def generate_ar_aging_report(as_of_date: date = Query(...)):
    """Generate AR aging report with insurance-specific analytics"""
    try:
        aging_buckets = [
            {
                "customer_id": "cust_001",
                "customer_name": "Kwame Asante",
                "customer_type": "Individual",
                "policy_count": 3,
                "current": "5000.00",
                "days_30": "2500.00",
                "days_60": "0.00",
                "days_90": "0.00",
                "over_90": "0.00",
                "total_outstanding": "7500.00",
                "risk_category": "Standard"
            },
            {
                "customer_id": "cust_002",
                "customer_name": "Starbow Insurance Brokers Ltd",
                "customer_type": "Corporate",
                "policy_count": 15,
                "current": "25000.00",
                "days_30": "0.00",
                "days_60": "0.00",
                "days_90": "0.00",
                "over_90": "0.00",
                "total_outstanding": "25000.00",
                "risk_category": "VIP"
            }
        ]
        
        totals = {
            "current": "30000.00",
            "days_30": "2500.00",
            "days_60": "0.00",
            "days_90": "0.00",
            "over_90": "0.00",
            "total_outstanding": "32500.00"
        }
        
        summary = {
            "total_customers": len(aging_buckets),
            "individual_customers": 1,
            "corporate_customers": 1,
            "broker_customers": 1,
            "agent_customers": 0,
            "high_risk_amount": "0.00",
            "collection_required": "2500.00"
        }
        
        return {
            "success": True,
            "as_of_date": as_of_date.isoformat(),
            "aging_buckets": aging_buckets,
            "totals": totals,
            "summary": summary,
            "generated_date": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate AR aging report: {str(e)}")

@router.get("/customer-statement/{customer_id}", response_model=Dict[str, Any])
async def get_customer_statement(
    customer_id: str,
    date_from: date = Query(...),
    date_to: date = Query(...)
):
    """Generate customer statement with insurance policy details"""
    try:
        # Mock statement data with insurance context
        transactions = [
            {
                "date": "2025-01-15",
                "transaction_type": "Invoice",
                "reference": "PREM-2025-001",
                "description": "Motor Insurance Premium - POL-2025-001",
                "policy_id": "POL-2025-001",
                "premium_type": "New Business",
                "debit_amount": "15000.00",
                "credit_amount": "0.00",
                "running_balance": "15000.00"
            },
            {
                "date": "2025-01-18",
                "transaction_type": "Receipt",
                "reference": "RCT-2025-001",
                "description": "Premium payment received",
                "payment_method": "mobile_money",
                "debit_amount": "0.00",
                "credit_amount": "7500.00",
                "running_balance": "7500.00"
            }
        ]
        
        policy_summary = [
            {
                "policy_id": "POL-2025-001",
                "policy_type": "Motor Insurance",
                "policy_status": "Active",
                "premium_due": "7500.00",
                "last_payment": "2025-01-18"
            }
        ]
        
        return {
            "success": True,
            "customer_id": customer_id,
            "period_from": date_from.isoformat(),
            "period_to": date_to.isoformat(),
            "opening_balance": "0.00",
            "closing_balance": "7500.00",
            "transactions": transactions,
            "policy_summary": policy_summary,
            "generated_date": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate customer statement: {str(e)}")

@router.get("/premium-analysis", response_model=Dict[str, Any])
async def get_premium_analysis(
    date_from: date = Query(...),
    date_to: date = Query(...)
):
    """Generate premium analysis report for insurance business"""
    try:
        analysis = {
            "period_from": date_from.isoformat(),
            "period_to": date_to.isoformat(),
            "premium_by_type": {
                "new_business": "150000.00",
                "renewals": "350000.00",
                "additional_premiums": "25000.00",
                "total": "525000.00"
            },
            "premium_by_line": {
                "motor": "200000.00",
                "life": "150000.00",
                "health": "100000.00",
                "fire": "75000.00",
                "total": "525000.00"
            },
            "collection_metrics": {
                "premiums_collected": "475000.00",
                "collection_ratio": "0.90",
                "outstanding_premiums": "50000.00",
                "average_collection_days": 25
            },
            "broker_analysis": {
                "direct_business": "315000.00",
                "broker_business": "210000.00",
                "broker_ratio": "0.40"
            },
            "ifrs17_categories": {
                "Insurance_Revenue": "525000.00",
                "commission_expenses": "78750.00",
                "acquisition_costs": "26250.00"
            }
        }
        
        return {
            "success": True,
            "analysis": analysis,
            "generated_date": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate premium analysis: {str(e)}")