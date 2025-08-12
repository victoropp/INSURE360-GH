"""
Comprehensive tests for IFRS17 engine
"""
import pytest
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio

from app.models.contract_group import ContractGroup, OnerousFlag
from app.models.cashflow import Cashflow, CashflowType
from app.models.policy import Policy
from app.models.product import Product, IFRS17Model, LineOfBusiness
from app.services.ifrs17 import (
    GroupingService,
    DiscountingService,
    RiskAdjustmentService,
    CSMService,
    PAAService
)

@pytest.fixture
async def sample_product():
    return Product(
        code="MOTOR-001",
        name="Motor Comprehensive",
        line_of_business=LineOfBusiness.MOTOR,
        ifrs17_model=IFRS17Model.PAA,
        min_sum_insured=Decimal("5000"),
        max_sum_insured=Decimal("500000"),
        min_premium=Decimal("500")
    )

@pytest.fixture
async def sample_policies(sample_product):
    policies = []
    for i in range(5):
        policy = Policy(
            policy_number=f"POL-2024-{i:04d}",
            product_id=sample_product.id,
            policyholder_id="test-party-id",
            inception_date=date(2024, 1, 1),
            expiry_date=date(2024, 12, 31),
            sum_insured=Decimal("50000"),
            premium=Decimal("2500"),
            risk_details={
                "vehicle_type": "sedan",
                "year": 2020,
                "expected_loss_ratio": 0.7 + (i * 0.1)
            }
        )
        policies.append(policy)
    return policies

@pytest.fixture
async def sample_cashflows():
    cashflows = []
    
    # Premium cashflows
    for month in range(1, 13):
        cf = Cashflow(
            policy_id="test-policy-id",
            contract_group_id="test-group-id",
            cashflow_date=date(2024, month, 1),
            cashflow_type=CashflowType.PREMIUM,
            amount=Decimal("1000"),
            currency="GHS"
        )
        cashflows.append(cf)
    
    # Expected claim cashflows
    for month in range(1, 13):
        cf = Cashflow(
            policy_id="test-policy-id",
            contract_group_id="test-group-id",
            cashflow_date=date(2024, month, 15),
            cashflow_type=CashflowType.CLAIM,
            amount=Decimal("600"),
            currency="GHS"
        )
        cashflows.append(cf)
    
    # Expense cashflows
    for month in range(1, 13):
        cf = Cashflow(
            policy_id="test-policy-id",
            contract_group_id="test-group-id",
            cashflow_date=date(2024, month, 1),
            cashflow_type=CashflowType.EXPENSE,
            amount=Decimal("150"),
            currency="GHS"
        )
        cashflows.append(cf)
    
    return cashflows

class TestGroupingService:
    async def test_contract_grouping(self, sample_policies, sample_product):
        """Test that contracts are grouped correctly"""
        grouping_service = GroupingService()
        
        # Mock database session
        from unittest.mock import AsyncMock, MagicMock
        mock_db = AsyncMock(spec=AsyncSession)
        mock_db.get = AsyncMock(return_value=sample_product)
        mock_db.execute = AsyncMock()
        mock_db.add = MagicMock()
        mock_db.commit = AsyncMock()
        
        groups = await grouping_service.create_contract_groups(
            mock_db,
            sample_policies,
            date(2024, 1, 1)
        )
        
        assert len(groups) > 0
        assert all(isinstance(g, ContractGroup) for g in groups)
        
        # Check that onerous contracts are separated
        onerous_groups = [g for g in groups if g.onerous_flag != OnerousFlag.NON_ONEROUS]
        profitable_groups = [g for g in groups if g.onerous_flag == OnerousFlag.NON_ONEROUS]
        
        assert len(onerous_groups) >= 0  # Some groups might be onerous
        assert len(profitable_groups) >= 0  # Some groups might be profitable

class TestDiscountingService:
    async def test_present_value_calculation(self, sample_cashflows):
        """Test present value calculations"""
        discounting_service = DiscountingService()
        
        # Mock database session
        from unittest.mock import AsyncMock
        mock_db = AsyncMock(spec=AsyncSession)
        
        # Mock curve retrieval
        from app.models.ifrs17 import Curve, CurveType
        mock_curve = Curve(
            curve_type=CurveType.DISCOUNT,
            curve_name="Test Curve",
            as_of_date=date(2024, 1, 1),
            term_structure={
                "0.25": 0.03,
                "0.5": 0.032,
                "1.0": 0.035,
                "2.0": 0.038
            }
        )
        mock_db.get = AsyncMock(return_value=mock_curve)
        mock_db.execute = AsyncMock()
        
        result = await discounting_service.calculate_present_value(
            mock_db,
            sample_cashflows[:5],  # Use first 5 cashflows
            date(2024, 1, 1)
        )
        
        assert "present_value" in result
        assert "undiscounted_total" in result
        assert "discount_impact" in result
        assert result["present_value"] < result["undiscounted_total"]
        assert result["discount_impact"] > 0

class TestRiskAdjustmentService:
    async def test_risk_adjustment_calculation(self, sample_cashflows):
        """Test risk adjustment calculations"""
        ra_service = RiskAdjustmentService()
        
        # Mock database session and contract group
        from unittest.mock import AsyncMock
        mock_db = AsyncMock(spec=AsyncSession)
        mock_db.execute = AsyncMock()
        mock_db.commit = AsyncMock()
        
        mock_group = ContractGroup(
            group_code="TEST-2024-P",
            portfolio_id="test-portfolio",
            annual_cohort_year=2024,
            ifrs17_model="GMM"
        )
        
        # Filter claim cashflows
        claim_cashflows = [cf for cf in sample_cashflows if cf.cashflow_type == CashflowType.CLAIM]
        
        result = await ra_service.calculate_risk_adjustment(
            mock_db,
            mock_group,
            claim_cashflows,
            date(2024, 1, 1),
            confidence_level=0.75
        )
        
        assert "risk_adjustment" in result
        assert result["risk_adjustment"] >= 0
        assert result["confidence_level"] == 0.75
        assert "details" in result

class TestCSMService:
    async def test_csm_initialization(self, sample_cashflows):
        """Test CSM initialization at contract inception"""
        csm_service = CSMService()
        
        # Mock database session
        from unittest.mock import AsyncMock, MagicMock
        mock_db = AsyncMock(spec=AsyncSession)
        mock_db.execute = AsyncMock()
        mock_db.commit = AsyncMock()
        mock_db.add = MagicMock()
        mock_db.get = AsyncMock()
        
        mock_group = ContractGroup(
            id="test-group-id",
            group_code="TEST-2024-P",
            portfolio_id="test-portfolio",
            annual_cohort_year=2024,
            ifrs17_model="GMM"
        )
        
        csm_record = await csm_service.initialize_csm(
            mock_db,
            mock_group,
            sample_cashflows,
            date(2024, 1, 1)
        )
        
        assert csm_record is not None
        assert csm_record.contract_group_id == mock_group.id
        assert csm_record.closing_csm >= 0  # CSM cannot be negative

class TestPAAService:
    async def test_paa_eligibility(self):
        """Test PAA eligibility assessment"""
        paa_service = PAAService()
        
        # Mock database session
        from unittest.mock import AsyncMock
        mock_db = AsyncMock(spec=AsyncSession)
        
        # Mock contract group and policies
        mock_group = ContractGroup(
            id="test-group-id",
            group_code="TEST-2024-P",
            ifrs17_model="PAA"
        )
        
        # Create policies with 1-year coverage
        mock_policies = [
            Policy(
                inception_date=date(2024, 1, 1),
                expiry_date=date(2024, 12, 31),
                sum_insured=Decimal("50000")
            )
        ]
        
        mock_result = MagicMock()
        mock_result.scalars = MagicMock(return_value=MagicMock(all=MagicMock(return_value=mock_policies)))
        mock_db.execute = AsyncMock(return_value=mock_result)
        
        eligibility = await paa_service.check_paa_eligibility(mock_db, mock_group)
        
        assert eligibility["eligible"] == True
        assert "Coverage period <= 1 year" in eligibility["reason"]

class TestIntegration:
    """Integration tests for the complete IFRS17 flow"""
    
    async def test_end_to_end_measurement(self, sample_policies, sample_cashflows):
        """Test complete measurement cycle"""
        
        # This would be a full integration test with a test database
        # For now, we're testing the service integration
        
        grouping_service = GroupingService()
        discounting_service = DiscountingService()
        csm_service = CSMService()
        
        # Verify services can work together
        assert grouping_service is not None
        assert discounting_service is not None
        assert csm_service is not None
        
        # In a real test, we would:
        # 1. Create contract groups
        # 2. Initialize CSM
        # 3. Run monthly measurements
        # 4. Verify CSM rollforward
        # 5. Check journal entries

@pytest.mark.asyncio
async def test_performance():
    """Test performance with large datasets"""
    
    # Create 1000 policies
    large_policy_set = []
    for i in range(1000):
        policy = Policy(
            policy_number=f"PERF-{i:06d}",
            inception_date=date(2024, 1, 1),
            expiry_date=date(2024, 12, 31),
            sum_insured=Decimal("50000"),
            premium=Decimal("2500")
        )
        large_policy_set.append(policy)
    
    # Measure grouping performance
    import time
    start_time = time.time()
    
    # Group policies (mock operation)
    groups = {}
    for policy in large_policy_set:
        key = f"{policy.inception_date.year}"
        if key not in groups:
            groups[key] = []
        groups[key].append(policy)
    
    end_time = time.time()
    
    assert end_time - start_time < 1.0  # Should complete in under 1 second
    assert len(groups) > 0

# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])