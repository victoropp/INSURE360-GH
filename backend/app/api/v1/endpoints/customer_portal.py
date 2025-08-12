from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
from datetime import datetime

router = APIRouter()

@router.post("/ai-assistant")
async def ai_assistant(request: Dict[str, Any]):
    """AI Assistant endpoint for customer queries"""
    query = request.get("query", "")
    language = request.get("language", "en")
    
    # Simulate AI response based on query
    responses = {
        "claim": "To file a claim, please visit the Claims section in your portal or call our 24/7 helpline at 0800-INSURE. You'll need your policy number and incident details.",
        "payment": "You can pay your premium through Mobile Money (MTN, Vodafone, AirtelTigo), bank transfer, or at any of our branch offices. Visit the Payments section to proceed.",
        "policy": "Your policy details are available in the Policies section. You can view coverage, premium amounts, and renewal dates.",
        "default": "I'm here to help! You can ask me about claims, payments, policies, or any insurance-related questions."
    }
    
    # Determine response based on keywords
    query_lower = query.lower()
    if "claim" in query_lower:
        response_text = responses["claim"]
        suggested_actions = [
            {"action": "File New Claim", "link": "/claims/new"},
            {"action": "Check Claim Status", "link": "/claims/status"}
        ]
    elif "payment" in query_lower or "premium" in query_lower:
        response_text = responses["payment"]
        suggested_actions = [
            {"action": "Make Payment", "link": "/payments/new"},
            {"action": "Payment History", "link": "/payments/history"}
        ]
    elif "policy" in query_lower:
        response_text = responses["policy"]
        suggested_actions = [
            {"action": "View Policies", "link": "/policies"},
            {"action": "Renew Policy", "link": "/policies/renew"}
        ]
    else:
        response_text = responses["default"]
        suggested_actions = [
            {"action": "View FAQ", "link": "/help/faq"},
            {"action": "Contact Support", "link": "/support"}
        ]
    
    return {
        "response": response_text,
        "suggested_actions": suggested_actions,
        "timestamp": datetime.now().isoformat(),
        "language": language
    }

@router.post("/transaction")
async def process_transaction(request: Dict[str, Any]):
    """Process customer transactions (payments, etc.)"""
    transaction_type = request.get("transaction_type")
    amount = request.get("amount", 0)
    payment_method = request.get("payment_method", "mobile_money")
    
    # Calculate rewards
    rewards_rate = 0.02  # 2% rewards
    rewards_earned = int(amount * rewards_rate)
    
    return {
        "status": "success",
        "transaction_id": f"TXN-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "amount": amount,
        "payment_method": payment_method,
        "rewards_earned": rewards_earned,
        "timestamp": datetime.now().isoformat(),
        "message": "Transaction processed successfully"
    }

@router.get("/notifications/{customer_id}")
async def get_notifications(customer_id: str):
    """Get customer notifications"""
    return {
        "notifications": [
            {
                "id": "NOTIF-001",
                "type": "payment_reminder",
                "title": "Premium Payment Due",
                "message": "Your motor insurance premium of GHS 2,500 is due on April 15, 2024",
                "date": "2024-04-10",
                "read": False,
                "priority": "high"
            },
            {
                "id": "NOTIF-002",
                "type": "claim_update",
                "title": "Claim Status Update",
                "message": "Your claim CLM-2024-2001 is being processed. Expected completion: 3-5 business days",
                "date": "2024-04-08",
                "read": True,
                "priority": "medium"
            },
            {
                "id": "NOTIF-003",
                "type": "promotion",
                "title": "Special Offer: 15% Discount",
                "message": "Renew your policy early and get 15% discount on your premium!",
                "date": "2024-04-05",
                "read": False,
                "priority": "low"
            }
        ],
        "unread_count": 2
    }

@router.get("/rewards/{customer_id}")
async def get_rewards(customer_id: str):
    """Get customer rewards and loyalty information"""
    return {
        "customer_id": customer_id,
        "total_points": 2350,
        "tier": "Gold",
        "tier_benefits": [
            "10% premium discount",
            "Priority claim processing",
            "Free annual health check-up",
            "24/7 dedicated support"
        ],
        "points_to_next_tier": 650,
        "next_tier": "Platinum",
        "recent_earnings": [
            {
                "date": "2024-04-01",
                "description": "Premium payment - Motor Insurance",
                "points": 50
            },
            {
                "date": "2024-03-15",
                "description": "Policy renewal bonus",
                "points": 100
            },
            {
                "date": "2024-03-01",
                "description": "Referral bonus",
                "points": 200
            }
        ],
        "available_rewards": [
            {
                "id": "REWARD-001",
                "name": "GHS 100 Premium Credit",
                "points_required": 1000,
                "category": "discount"
            },
            {
                "id": "REWARD-002",
                "name": "Free Vehicle Inspection",
                "points_required": 500,
                "category": "service"
            },
            {
                "id": "REWARD-003",
                "name": "GHS 50 Fuel Voucher",
                "points_required": 750,
                "category": "voucher"
            }
        ]
    }

@router.post("/biometric/verify")
async def verify_biometric(request: Dict[str, Any]):
    """Verify customer biometric authentication"""
    auth_type = request.get("auth_type", "fingerprint")
    customer_id = request.get("customer_id")
    
    # Simulate biometric verification
    return {
        "verified": True,
        "auth_type": auth_type,
        "customer_id": customer_id,
        "timestamp": datetime.now().isoformat(),
        "confidence_score": 98.5,
        "message": "Biometric authentication successful"
    }

@router.get("/documents/{customer_id}")
async def get_documents(customer_id: str):
    """Get customer documents"""
    return {
        "documents": [
            {
                "id": "DOC-001",
                "name": "Motor Insurance Policy",
                "type": "policy",
                "policy_number": "POL-2024-1001",
                "upload_date": "2024-01-15",
                "size": "245 KB",
                "url": "/documents/download/DOC-001"
            },
            {
                "id": "DOC-002",
                "name": "Claim Form - CLM-2024-2001",
                "type": "claim",
                "claim_number": "CLM-2024-2001",
                "upload_date": "2024-03-15",
                "size": "1.2 MB",
                "url": "/documents/download/DOC-002"
            },
            {
                "id": "DOC-003",
                "name": "Premium Receipt - March 2024",
                "type": "receipt",
                "upload_date": "2024-03-01",
                "size": "125 KB",
                "url": "/documents/download/DOC-003"
            }
        ]
    }