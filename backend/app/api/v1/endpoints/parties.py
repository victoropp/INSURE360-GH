from fastapi import APIRouter, Query
from typing import List, Optional

router = APIRouter()

@router.get("/")
async def get_parties(
    party_type: Optional[str] = Query(None, description="Filter by party type: company, customer, employee")
):
    # Define data for different party types
    companies = [
        {
            "id": "COMP-001",
            "name": "ABC Motors Ltd",
            "type": "company",
            "registration_number": "C123456789",
            "tax_id": "TIN-123456",
            "email": "info@abcmotors.com.gh",
            "phone": "+233302123456",
            "address": "789 Industrial Area, Tema",
            "incorporation_date": "2010-01-15",
            "business_type": "Automotive",
            "policies": 5,
            "status": "active"
        },
        {
            "id": "COMP-002",
            "name": "XYZ Insurance Brokers",
            "type": "company",
            "registration_number": "C987654321",
            "tax_id": "TIN-654321",
            "email": "contact@xyzbrokers.gh",
            "phone": "+233302654321",
            "address": "100 Ring Road, Accra",
            "incorporation_date": "2015-06-20",
            "business_type": "Insurance Brokerage",
            "policies": 12,
            "status": "active"
        }
    ]
    
    customers = [
        {
            "id": "CUST-001",
            "name": "John Doe",
            "type": "customer",
            "customer_code": "CUST10001",
            "id_number": "GHA-123456789-1",
            "email": "john.doe@email.com",
            "phone": "+233244567890",
            "address": "123 Independence Avenue, Accra",
            "date_of_birth": "1985-03-15",
            "kyc_status": "verified",
            "risk_rating": "low",
            "policies": 2,
            "status": "active"
        },
        {
            "id": "CUST-002", 
            "name": "Jane Smith",
            "type": "customer",
            "customer_code": "CUST10002",
            "id_number": "GHA-987654321-2",
            "email": "jane.smith@email.com",
            "phone": "+233244123456",
            "address": "456 Castle Road, Kumasi",
            "date_of_birth": "1990-07-22",
            "kyc_status": "verified",
            "risk_rating": "medium",
            "policies": 1,
            "status": "active"
        }
    ]
    
    employees = [
        {
            "id": "EMP-001",
            "name": "Kwame Asante",
            "type": "employee",
            "employee_code": "EMP2024001",
            "email": "kwame.asante@insure360.gh",
            "phone": "+233244111222",
            "position": "Insurance Agent",
            "department": "Sales",
            "salary": 5000.00,
            "hire_date": "2022-03-01",
            "status": "active"
        },
        {
            "id": "EMP-002",
            "name": "Akosua Mensah",
            "type": "employee",
            "employee_code": "EMP2024002",
            "email": "akosua.mensah@insure360.gh",
            "phone": "+233244333444",
            "position": "Claims Processor",
            "department": "Claims",
            "salary": 4500.00,
            "hire_date": "2021-06-15",
            "status": "active"
        }
    ]
    
    # Return filtered results based on party_type
    if party_type == "company":
        return companies
    elif party_type == "customer":
        return customers
    elif party_type == "employee":
        return employees
    else:
        # Return all parties if no filter
        all_parties = companies + customers + employees
        return all_parties

@router.get("/{party_id}")
async def get_party(party_id: str):
    return {
        "id": party_id,
        "name": "John Doe",
        "type": "individual",
        "id_number": "GHA-123456789-1",
        "email": "john.doe@email.com", 
        "phone": "+233244567890",
        "address": "123 Independence Avenue, Accra",
        "date_of_birth": "1985-03-15",
        "occupation": "Software Engineer",
        "income_bracket": "50000-100000",
        "policies": [
            {
                "policy_number": "POL-2024-001",
                "product": "Motor Comprehensive",
                "status": "active",
                "premium": 2500.00
            },
            {
                "policy_number": "POL-2024-015",
                "product": "Property Fire",
                "status": "active", 
                "premium": 1800.00
            }
        ],
        "claims": [
            {
                "claim_number": "CLM-2024-001",
                "policy": "POL-2024-001",
                "status": "investigating",
                "amount": 15000.00
            }
        ],
        "status": "active",
        "created_date": "2024-01-01",
        "last_updated": "2024-08-09"
    }

@router.post("/")
async def create_party(party_data: dict):
    return {
        "party_id": "PARTY-004",
        "status": "created",
        "message": "Party created successfully"
    }