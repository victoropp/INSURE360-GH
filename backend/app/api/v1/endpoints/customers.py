from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel

router = APIRouter()

class Customer(BaseModel):
    id: Optional[str] = None
    customer_code: str
    name: str
    email: str
    phone: str
    address: str
    date_of_birth: Optional[str] = None
    id_number: Optional[str] = None
    kyc_status: str = "pending"
    risk_rating: str = "medium"
    status: str = "active"
    created_date: Optional[str] = None
    
# In-memory storage for demo
customers_db = [
    {
        "id": "CUST-001",
        "customer_code": "CUST10001",
        "name": "Sarah Johnson",
        "email": "sarah.johnson@example.com",
        "phone": "+233 24 123 4567",
        "address": "123 Independence Ave, Accra",
        "date_of_birth": "1985-06-15",
        "id_number": "GHA-123456789",
        "kyc_status": "verified",
        "risk_rating": "low",
        "status": "active",
        "created_date": "2024-01-15",
        "policies": ["POL-2024-1001", "POL-2024-1002"],
        "total_premium": 4300.00
    },
    {
        "id": "CUST-002",
        "customer_code": "CUST10002",
        "name": "Michael Osei",
        "email": "michael.osei@example.com",
        "phone": "+233 20 987 6543",
        "address": "456 Kwame Nkrumah Circle, Accra",
        "date_of_birth": "1990-03-22",
        "id_number": "GHA-987654321",
        "kyc_status": "verified",
        "risk_rating": "medium",
        "status": "active",
        "created_date": "2024-02-10",
        "policies": ["POL-2024-2001"],
        "total_premium": 1800.00
    },
    {
        "id": "CUST-003",
        "customer_code": "CUST10003",
        "name": "Akosua Mensah",
        "email": "akosua.mensah@example.com",
        "phone": "+233 26 555 1234",
        "address": "789 Oxford Street, Osu",
        "date_of_birth": "1978-11-30",
        "id_number": "GHA-456789123",
        "kyc_status": "pending",
        "risk_rating": "low",
        "status": "active",
        "created_date": "2024-03-05",
        "policies": ["POL-2024-3001", "POL-2024-3002"],
        "total_premium": 5600.00
    }
]

@router.get("/")
async def get_customers(
    status: Optional[str] = Query(None, description="Filter by status"),
    kyc_status: Optional[str] = Query(None, description="Filter by KYC status"),
    search: Optional[str] = Query(None, description="Search by name or email")
):
    """Get all customers with optional filters"""
    result = customers_db.copy()
    
    if status:
        result = [c for c in result if c.get("status") == status]
    
    if kyc_status:
        result = [c for c in result if c.get("kyc_status") == kyc_status]
    
    if search:
        search_lower = search.lower()
        result = [c for c in result if 
                  search_lower in c.get("name", "").lower() or 
                  search_lower in c.get("email", "").lower()]
    
    return result

@router.get("/{customer_id}")
async def get_customer(customer_id: str):
    """Get a specific customer by ID"""
    customer = next((c for c in customers_db if c["id"] == customer_id), None)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.post("/")
async def create_customer(customer: Customer):
    """Create a new customer"""
    new_customer = customer.dict()
    new_customer["id"] = f"CUST-{len(customers_db) + 1:03d}"
    new_customer["created_date"] = datetime.now().strftime("%Y-%m-%d")
    new_customer["policies"] = []
    new_customer["total_premium"] = 0.00
    
    customers_db.append(new_customer)
    return new_customer

@router.put("/{customer_id}")
async def update_customer(customer_id: str, customer: Customer):
    """Update an existing customer"""
    existing_customer = next((c for c in customers_db if c["id"] == customer_id), None)
    if not existing_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    update_data = customer.dict(exclude_unset=True)
    for key, value in update_data.items():
        existing_customer[key] = value
    
    return existing_customer

@router.delete("/{customer_id}")
async def delete_customer(customer_id: str):
    """Delete a customer"""
    global customers_db
    customers_db = [c for c in customers_db if c["id"] != customer_id]
    return {"message": "Customer deleted successfully"}

@router.get("/{customer_id}/policies")
async def get_customer_policies(customer_id: str):
    """Get all policies for a customer"""
    customer = next((c for c in customers_db if c["id"] == customer_id), None)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return {
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "policies": [
            {
                "policy_number": "POL-2024-1001",
                "type": "Motor Comprehensive",
                "status": "active",
                "premium": 2500.00,
                "start_date": "2024-01-15",
                "end_date": "2025-01-14"
            },
            {
                "policy_number": "POL-2024-1002",
                "type": "Health Insurance",
                "status": "active",
                "premium": 1800.00,
                "start_date": "2024-02-01",
                "end_date": "2025-01-31"
            }
        ]
    }

@router.get("/{customer_id}/claims")
async def get_customer_claims(customer_id: str):
    """Get all claims for a customer"""
    customer = next((c for c in customers_db if c["id"] == customer_id), None)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return {
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "claims": [
            {
                "claim_number": "CLM-2024-2001",
                "policy_number": "POL-2024-1001",
                "type": "Motor Accident",
                "status": "processing",
                "amount": 15000.00,
                "date_filed": "2024-03-15",
                "expected_settlement": "2024-03-22"
            }
        ]
    }