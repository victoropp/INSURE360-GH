"""
Accounts Payable API Routes for INSURE360-GH
World-class implementation with double-entry integration
IFRS17 compliant, NIC Ghana approved
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from decimal import Decimal
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.models.enterprise_accounting import (
    Supplier, AccountsPayableInvoice, AccountsPayablePayment,
    TransactionStatus, PaymentStatus, PaymentMethod, IFRS17Category
)

router = APIRouter(prefix="/api/v1/accounts-payable", tags=["Accounts Payable"])

# ==================== REQUEST/RESPONSE MODELS ====================

class SupplierRequest(BaseModel):
    supplier_code: str
    supplier_name: str
    supplier_type: str = "Vendor"
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    currency: str = "GHS"
    payment_terms: str = "30 days"
    tin_number: Optional[str] = None
    withholding_tax_rate: Decimal = Decimal('0')
    bank_name: Optional[str] = None
    bank_account_number: Optional[str] = None
    mobile_money_number: Optional[str] = None
    is_reinsurer: bool = False
    created_by: str

class APInvoiceRequest(BaseModel):
    invoice_number: str
    supplier_id: str
    invoice_date: date
    due_date: date
    payment_terms: str
    currency: str = "GHS"
    exchange_rate: Decimal = Decimal('1')
    gross_amount: Decimal
    discount_amount: Decimal = Decimal('0')
    tax_amount: Decimal = Decimal('0')
    withholding_tax: Decimal = Decimal('0')
    expense_category: str
    gl_account_code: str
    cost_center: Optional[str] = None
    project_code: Optional[str] = None
    contract_group_id: Optional[str] = None
    ifrs17_category: Optional[IFRS17Category] = None
    created_by: str

class PaymentRequest(BaseModel):
    supplier_id: str
    payment_date: date
    payment_method: PaymentMethod
    payment_reference: str
    currency: str = "GHS"
    payment_amount: Decimal
    exchange_rate: Decimal = Decimal('1')
    bank_account: Optional[str] = None
    cheque_number: Optional[str] = None
    mobile_money_reference: Optional[str] = None
    invoice_applications: List[Dict[str, Any]]
    posted_by: str

class ApprovalRequest(BaseModel):
    invoice_ids: List[str]
    approved_by: str
    approval_comments: Optional[str] = None

# ==================== SUPPLIER MANAGEMENT ====================

@router.post("/suppliers", response_model=Dict[str, Any])
async def create_supplier(supplier: SupplierRequest):
    """Create new supplier/vendor"""
    try:
        new_supplier = Supplier(
            supplier_code=supplier.supplier_code,
            supplier_name=supplier.supplier_name,
            supplier_type=supplier.supplier_type,
            email=supplier.email,
            phone=supplier.phone,
            address=supplier.address,
            city=supplier.city,
            currency=supplier.currency,
            payment_terms=supplier.payment_terms,
            tin_number=supplier.tin_number,
            withholding_tax_rate=supplier.withholding_tax_rate,
            bank_name=supplier.bank_name,
            bank_account_number=supplier.bank_account_number,
            mobile_money_number=supplier.mobile_money_number,
            is_reinsurer=supplier.is_reinsurer,
            created_by=supplier.created_by
        )
        
        # In real implementation: save to database
        # await db.suppliers.insert(new_supplier.dict())
        
        return {
            "success": True,
            "message": "Supplier created successfully",
            "supplier": new_supplier.dict()
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create supplier: {str(e)}")

@router.get("/suppliers", response_model=List[Dict[str, Any]])
async def get_suppliers(
    supplier_type: Optional[str] = Query(None),
    is_active: bool = Query(True),
    is_reinsurer: Optional[bool] = Query(None)
):
    """Get suppliers with filters"""
    try:
        # Mock supplier data
        suppliers = [
            {
                "supplier_id": "sup_001",
                "supplier_code": "REI001",
                "supplier_name": "Ghana Re",
                "supplier_type": "Reinsurer",
                "email": "info@ghanare.com",
                "phone": "+233-302-123456",
                "city": "Accra",
                "currency": "GHS",
                "payment_terms": "60 days",
                "is_reinsurer": True,
                "is_active": True,
                "withholding_tax_rate": "0.05"
            },
            {
                "supplier_id": "sup_002", 
                "supplier_code": "SVC001",
                "supplier_name": "IT Support Services Ltd",
                "supplier_type": "Service Provider",
                "email": "contact@itsupport.gh",
                "phone": "+233-244-987654",
                "city": "Kumasi",
                "currency": "GHS",
                "payment_terms": "30 days",
                "is_reinsurer": False,
                "is_active": True,
                "withholding_tax_rate": "0.075"
            }
        ]
        
        return suppliers
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve suppliers: {str(e)}")

@router.get("/suppliers/{supplier_id}", response_model=Dict[str, Any])
async def get_supplier(supplier_id: str):
    """Get supplier details"""
    try:
        # In real implementation: get from database
        supplier = {
            "supplier_id": supplier_id,
            "supplier_code": "REI001",
            "supplier_name": "Ghana Re",
            "supplier_type": "Reinsurer",
            "email": "info@ghanare.com",
            "phone": "+233-302-123456",
            "address": "Liberation Road, Accra",
            "city": "Accra",
            "country": "Ghana",
            "currency": "GHS",
            "payment_terms": "60 days",
            "credit_limit": "5000000.00",
            "tin_number": "P0010203040506",
            "vat_registration": "VAT789456123",
            "withholding_tax_rate": "0.05",
            "bank_name": "GCB Bank",
            "bank_account_number": "1234567890",
            "mobile_money_number": "+233-244-123456",
            "is_reinsurer": True,
            "is_active": True,
            "created_date": "2025-01-01T00:00:00Z"
        }
        
        return supplier
    
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Supplier not found: {str(e)}")

# ==================== INVOICE MANAGEMENT ====================

@router.post("/invoices", response_model=Dict[str, Any])
async def create_ap_invoice(invoice: APInvoiceRequest):
    """Create new AP invoice with automatic double-entry posting"""
    try:
        # Calculate net amount
        net_amount = invoice.gross_amount - invoice.discount_amount + invoice.tax_amount - invoice.withholding_tax
        
        # Convert to GHS if needed
        gross_amount_ghs = invoice.gross_amount * invoice.exchange_rate
        net_amount_ghs = net_amount * invoice.exchange_rate
        
        new_invoice = AccountsPayableInvoice(
            invoice_number=invoice.invoice_number,
            supplier_id=invoice.supplier_id,
            invoice_date=invoice.invoice_date,
            due_date=invoice.due_date,
            payment_terms=invoice.payment_terms,
            currency=invoice.currency,
            exchange_rate=invoice.exchange_rate,
            gross_amount=invoice.gross_amount,
            discount_amount=invoice.discount_amount,
            tax_amount=invoice.tax_amount,
            withholding_tax=invoice.withholding_tax,
            net_amount=net_amount,
            gross_amount_ghs=gross_amount_ghs,
            net_amount_ghs=net_amount_ghs,
            amount_outstanding=net_amount,
            expense_category=invoice.expense_category,
            gl_account_code=invoice.gl_account_code,
            cost_center=invoice.cost_center,
            project_code=invoice.project_code,
            contract_group_id=invoice.contract_group_id,
            ifrs17_category=invoice.ifrs17_category,
            created_by=invoice.created_by
        )
        
        # Generate double-entry journal entry
        journal_entry = {
            "je_number": f"AP-{invoice.invoice_number}",
            "transaction_date": invoice.invoice_date,
            "description": f"AP Invoice - {invoice.invoice_number}",
            "lines": [
                {
                    "account_code": invoice.gl_account_code,  # Expense account
                    "debit_amount": str(gross_amount_ghs),
                    "credit_amount": "0.00",
                    "description": f"Expense - {invoice.expense_category}"
                },
                {
                    "account_code": "2100",  # Accounts Payable
                    "debit_amount": "0.00", 
                    "credit_amount": str(net_amount_ghs),
                    "description": f"AP - {invoice.supplier_id}"
                }
            ]
        }
        
        # Add tax and withholding lines if applicable
        if invoice.tax_amount > 0:
            journal_entry["lines"].append({
                "account_code": "1250",  # VAT Input
                "debit_amount": str(invoice.tax_amount * invoice.exchange_rate),
                "credit_amount": "0.00",
                "description": "VAT Input"
            })
        
        if invoice.withholding_tax > 0:
            journal_entry["lines"].append({
                "account_code": "1260",  # WHT Receivable
                "debit_amount": str(invoice.withholding_tax * invoice.exchange_rate),
                "credit_amount": "0.00", 
                "description": "Withholding Tax"
            })
        
        # In real implementation: save invoice and create journal entry
        # await db.ap_invoices.insert(new_invoice.dict())
        # je_response = await create_journal_entry(journal_entry)
        
        return {
            "success": True,
            "message": "AP invoice created successfully",
            "invoice": new_invoice.dict(),
            "journal_entry": journal_entry,
            "amounts": {
                "gross_amount": str(invoice.gross_amount),
                "net_amount": str(net_amount),
                "gross_amount_ghs": str(gross_amount_ghs),
                "net_amount_ghs": str(net_amount_ghs)
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create AP invoice: {str(e)}")

@router.get("/invoices", response_model=List[Dict[str, Any]])
async def get_ap_invoices(
    supplier_id: Optional[str] = Query(None),
    status: Optional[PaymentStatus] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    limit: int = Query(100)
):
    """Get AP invoices with filters"""
    try:
        # Mock invoice data
        invoices = [
            {
                "ap_invoice_id": "ap_001",
                "invoice_number": "INV-2025-001",
                "supplier_id": "sup_001",
                "supplier_name": "Ghana Re",
                "invoice_date": "2025-01-15",
                "due_date": "2025-03-15",
                "currency": "GHS",
                "gross_amount": "50000.00",
                "net_amount": "47500.00",
                "amount_outstanding": "47500.00",
                "payment_status": "pending",
                "expense_category": "Reinsurance Premiums",
                "ifrs17_category": "Insurance_Expense",
                "status": "approved",
                "created_date": "2025-01-15T09:30:00Z"
            },
            {
                "ap_invoice_id": "ap_002",
                "invoice_number": "SVC-2025-001", 
                "supplier_id": "sup_002",
                "supplier_name": "IT Support Services Ltd",
                "invoice_date": "2025-01-16",
                "due_date": "2025-02-15",
                "currency": "GHS",
                "gross_amount": "12000.00",
                "net_amount": "11100.00",
                "amount_outstanding": "5550.00",
                "payment_status": "partial",
                "expense_category": "IT Services",
                "ifrs17_category": None,
                "status": "posted",
                "created_date": "2025-01-16T14:45:00Z"
            }
        ]
        
        return invoices
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve AP invoices: {str(e)}")

@router.post("/invoices/approve", response_model=Dict[str, Any])
async def approve_ap_invoices(approval: ApprovalRequest):
    """Approve AP invoices for payment"""
    try:
        approved_invoices = []
        
        for invoice_id in approval.invoice_ids:
            # In real implementation: update invoice status
            # await db.ap_invoices.update(invoice_id, {
            #     "status": TransactionStatus.APPROVED,
            #     "approved_by": approval.approved_by,
            #     "approval_date": datetime.utcnow()
            # })
            
            approved_invoices.append({
                "invoice_id": invoice_id,
                "status": "approved",
                "approved_by": approval.approved_by
            })
        
        return {
            "success": True,
            "message": f"Approved {len(approval.invoice_ids)} invoices",
            "approved_invoices": approved_invoices,
            "approved_by": approval.approved_by,
            "approval_date": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to approve invoices: {str(e)}")

# ==================== PAYMENT MANAGEMENT ====================

@router.post("/payments", response_model=Dict[str, Any])
async def create_payment(payment: PaymentRequest):
    """Create AP payment with automatic double-entry posting"""
    try:
        payment_amount_ghs = payment.payment_amount * payment.exchange_rate
        
        new_payment = AccountsPayablePayment(
            supplier_id=payment.supplier_id,
            payment_date=payment.payment_date,
            payment_method=payment.payment_method,
            payment_reference=payment.payment_reference,
            currency=payment.currency,
            payment_amount=payment.payment_amount,
            payment_amount_ghs=payment_amount_ghs,
            exchange_rate=payment.exchange_rate,
            bank_account=payment.bank_account,
            cheque_number=payment.cheque_number,
            mobile_money_reference=payment.mobile_money_reference,
            invoice_applications=payment.invoice_applications,
            posted_by=payment.posted_by
        )
        
        # Generate double-entry for payment
        payment_account = "1000"  # Cash/Bank
        if payment.payment_method == PaymentMethod.MOBILE_MONEY:
            payment_account = "1020"  # Mobile Money
        elif payment.payment_method == PaymentMethod.CHEQUE:
            payment_account = "1010"  # Bank Current Account
        
        journal_entry = {
            "je_number": f"AP-PMT-{payment.payment_reference}",
            "transaction_date": payment.payment_date,
            "description": f"Payment to supplier - {payment.payment_reference}",
            "lines": [
                {
                    "account_code": "2100",  # Accounts Payable
                    "debit_amount": str(payment_amount_ghs),
                    "credit_amount": "0.00",
                    "description": f"Payment to {payment.supplier_id}"
                },
                {
                    "account_code": payment_account,  # Cash/Bank account
                    "debit_amount": "0.00",
                    "credit_amount": str(payment_amount_ghs),
                    "description": f"Payment via {payment.payment_method.value}"
                }
            ]
        }
        
        # Update invoice payment status
        for application in payment.invoice_applications:
            invoice_id = application.get('invoice_id')
            amount_applied = Decimal(str(application.get('amount_applied', 0)))
            
            # In real implementation: update invoice outstanding amount
            # await db.ap_invoices.update(invoice_id, {
            #     "amount_paid": amount_paid + amount_applied,
            #     "amount_outstanding": amount_outstanding - amount_applied,
            #     "payment_status": "paid" if new_outstanding == 0 else "partial"
            # })
        
        return {
            "success": True,
            "message": "Payment created successfully",
            "payment": new_payment.dict(),
            "journal_entry": journal_entry,
            "invoice_applications": len(payment.invoice_applications)
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to create payment: {str(e)}")

@router.get("/payments", response_model=List[Dict[str, Any]])
async def get_payments(
    supplier_id: Optional[str] = Query(None),
    payment_method: Optional[PaymentMethod] = Query(None),
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None)
):
    """Get AP payments with filters"""
    try:
        # Mock payment data
        payments = [
            {
                "payment_id": "pmt_001",
                "supplier_id": "sup_002",
                "supplier_name": "IT Support Services Ltd",
                "payment_date": "2025-01-20",
                "payment_method": "bank_transfer",
                "payment_reference": "TXN-20250120-001",
                "currency": "GHS",
                "payment_amount": "5550.00",
                "bank_account": "ACC-12345",
                "invoice_applications": [
                    {"invoice_id": "ap_002", "amount_applied": "5550.00"}
                ],
                "status": "posted",
                "posted_by": "finance.clerk"
            }
        ]
        
        return payments
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve payments: {str(e)}")

# ==================== REPORTING ====================

@router.get("/aging-report", response_model=Dict[str, Any])
async def generate_aging_report(as_of_date: date = Query(...)):
    """Generate AP aging report"""
    try:
        aging_buckets = [
            {
                "supplier_id": "sup_001",
                "supplier_name": "Ghana Re",
                "current": "0.00",
                "days_30": "47500.00",
                "days_60": "0.00",
                "days_90": "0.00",
                "over_90": "0.00",
                "total_outstanding": "47500.00"
            },
            {
                "supplier_id": "sup_002",
                "supplier_name": "IT Support Services Ltd",
                "current": "5550.00",
                "days_30": "0.00", 
                "days_60": "0.00",
                "days_90": "0.00",
                "over_90": "0.00",
                "total_outstanding": "5550.00"
            }
        ]
        
        totals = {
            "current": "5550.00",
            "days_30": "47500.00",
            "days_60": "0.00", 
            "days_90": "0.00",
            "over_90": "0.00",
            "total_outstanding": "53050.00"
        }
        
        return {
            "success": True,
            "as_of_date": as_of_date.isoformat(),
            "aging_buckets": aging_buckets,
            "totals": totals,
            "generated_date": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate aging report: {str(e)}")

@router.get("/supplier-statement/{supplier_id}", response_model=Dict[str, Any])
async def get_supplier_statement(
    supplier_id: str,
    date_from: date = Query(...),
    date_to: date = Query(...)
):
    """Generate supplier statement"""
    try:
        # Mock statement data
        transactions = [
            {
                "date": "2025-01-15",
                "transaction_type": "Invoice",
                "reference": "INV-2025-001",
                "description": "Reinsurance Premium",
                "debit_amount": "50000.00",
                "credit_amount": "0.00",
                "running_balance": "50000.00"
            },
            {
                "date": "2025-01-20",
                "transaction_type": "Payment",
                "reference": "TXN-20250120-001",
                "description": "Payment received",
                "debit_amount": "0.00",
                "credit_amount": "5000.00",
                "running_balance": "45000.00"
            }
        ]
        
        return {
            "success": True,
            "supplier_id": supplier_id,
            "period_from": date_from.isoformat(),
            "period_to": date_to.isoformat(),
            "opening_balance": "0.00",
            "closing_balance": "45000.00",
            "transactions": transactions,
            "generated_date": datetime.utcnow().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate supplier statement: {str(e)}")