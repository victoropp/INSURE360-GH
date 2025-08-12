from typing import Dict, Any
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

class PricingService:
    
    async def calculate_premium(
        self,
        db: AsyncSession,
        product: Any,
        sum_insured: Decimal,
        risk_details: Dict
    ) -> Dict:
        """Calculate insurance premium"""
        
        # Simple premium calculation
        base_rate = 0.05  # 5% of sum insured
        base_premium = float(sum_insured) * base_rate
        
        # Apply risk factors
        risk_factor = 1.0
        if risk_details:
            risk_factor = risk_details.get("risk_factor", 1.0)
        
        adjusted_premium = base_premium * risk_factor
        
        # Add taxes and fees
        tax_rate = 0.125  # 12.5%
        tax_amount = adjusted_premium * tax_rate
        
        total_premium = adjusted_premium + tax_amount
        
        return {
            "base_premium": Decimal(str(base_premium)),
            "total_premium": Decimal(str(total_premium)),
            "rating_factors": {
                "base_rate": base_rate,
                "risk_factor": risk_factor,
                "tax_rate": tax_rate
            },
            "discounts": [],
            "loadings": []
        }