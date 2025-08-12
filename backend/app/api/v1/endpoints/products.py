from fastapi import APIRouter
from typing import List

router = APIRouter()

@router.get("/")
async def get_products():
    return {
        "products": [
            {
                "id": "MOTOR-COMP-001",
                "name": "Motor Comprehensive", 
                "line_of_business": "motor",
                "ifrs17_model": "PAA",
                "active": True,
                "base_premium": 2500.00,
                "max_sum_assured": 200000.00,
                "features": ["Third Party", "Fire & Theft", "Comprehensive"],
                "rating_factors": ["age", "vehicle_type", "location", "usage"]
            },
            {
                "id": "PROPERTY-FIRE-001",
                "name": "Property Fire Insurance",
                "line_of_business": "property",
                "ifrs17_model": "PAA", 
                "active": True,
                "base_premium": 1800.00,
                "max_sum_assured": 5000000.00,
                "features": ["Fire", "Lightning", "Explosion"],
                "rating_factors": ["property_type", "location", "construction", "value"]
            },
            {
                "id": "LIFE-TERM-001",
                "name": "Term Life Insurance",
                "line_of_business": "life",
                "ifrs17_model": "GMM",
                "active": True,
                "base_premium": 5000.00,
                "max_sum_assured": 1000000.00,
                "features": ["Death Benefit", "Terminal Illness", "Disability"],
                "rating_factors": ["age", "gender", "health", "occupation"]
            }
        ],
        "total": 3
    }

@router.get("/{product_id}")
async def get_product(product_id: str):
    return {
        "id": product_id,
        "name": "Motor Comprehensive",
        "line_of_business": "motor", 
        "ifrs17_model": "PAA",
        "active": True,
        "base_premium": 2500.00,
        "max_sum_assured": 200000.00,
        "features": ["Third Party", "Fire & Theft", "Comprehensive"],
        "rating_factors": ["age", "vehicle_type", "location", "usage"],
        "pricing_rules": {
            "age_factors": {"18-25": 1.5, "26-35": 1.2, "36-50": 1.0, "51-65": 1.1, "65+": 1.3},
            "location_factors": {"Accra": 1.2, "Kumasi": 1.1, "Takoradi": 1.0, "Other": 0.9},
            "vehicle_factors": {"Saloon": 1.0, "SUV": 1.3, "Pickup": 1.2, "Bus": 1.8}
        },
        "underwriting_rules": {
            "max_age": 75,
            "min_age": 18,
            "required_documents": ["Drivers License", "Vehicle Registration", "Previous Insurance"]
        }
    }

@router.post("/{product_id}/quote")
async def generate_quote(product_id: str, quote_request: dict):
    base_premium = 2500.00
    
    # Apply rating factors
    age_factor = 1.2
    location_factor = 1.1
    vehicle_factor = 1.0
    
    gross_premium = base_premium * age_factor * location_factor * vehicle_factor
    tax_amount = gross_premium * 0.125  # 12.5% tax
    total_premium = gross_premium + tax_amount
    
    return {
        "quote_id": "QT-2024-001",
        "product_id": product_id,
        "gross_premium": round(gross_premium, 2),
        "tax_amount": round(tax_amount, 2),
        "total_premium": round(total_premium, 2),
        "sum_assured": quote_request.get("sum_assured", 75000.00),
        "valid_until": "2024-09-08T23:59:59Z",
        "rating_factors_applied": {
            "age_factor": age_factor,
            "location_factor": location_factor,
            "vehicle_factor": vehicle_factor
        },
        "underwriting_decision": "approved",
        "risk_score": 0.65
    }