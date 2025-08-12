from typing import List, Dict, Optional
from datetime import datetime, date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import logging

from app.models.policy import Policy
from app.models.contract_group import ContractGroup, OnerousFlag, AggregationBasis
from app.models.product import Product
from app.models.cashflow import Cashflow

logger = logging.getLogger(__name__)

class GroupingService:
    
    async def create_contract_groups(
        self,
        db: AsyncSession,
        policies: List[Policy],
        assessment_date: date
    ) -> List[ContractGroup]:
        
        groups_dict = {}
        
        for policy in policies:
            product = await db.get(Product, policy.product_id)
            
            group_key = self._get_group_key(policy, product, assessment_date)
            
            if group_key not in groups_dict:
                groups_dict[group_key] = {
                    'policies': [],
                    'product': product,
                    'cohort_year': policy.inception_date.year
                }
            
            groups_dict[group_key]['policies'].append(policy)
        
        contract_groups = []
        for group_key, group_data in groups_dict.items():
            onerous_flag = await self._assess_onerousness(
                db, group_data['policies'], assessment_date
            )
            
            contract_group = ContractGroup(
                group_code=group_key,
                portfolio_id=group_data['product'].id,
                annual_cohort_year=group_data['cohort_year'],
                inception_period=f"{group_data['cohort_year']}-Q1",
                onerous_flag=onerous_flag,
                aggregation_basis=AggregationBasis.ANNUAL_COHORT,
                ifrs17_model=group_data['product'].ifrs17_model.value,
                coverage_units_method="sum_insured",
                locked_in_assumptions=await self._get_locked_in_assumptions(
                    db, group_data['policies'], assessment_date
                )
            )
            
            db.add(contract_group)
            contract_groups.append(contract_group)
            
            for policy in group_data['policies']:
                policy.contract_group_id = contract_group.id
        
        await db.commit()
        return contract_groups
    
    def _get_group_key(
        self,
        policy: Policy,
        product: Product,
        assessment_date: date
    ) -> str:
        
        portfolio = f"{product.line_of_business.value}"
        cohort = f"{policy.inception_date.year}"
        profitability = "O" if self._is_expected_onerous(policy) else "P"
        
        return f"{portfolio}_{cohort}_{profitability}"
    
    def _is_expected_onerous(self, policy: Policy) -> bool:
        
        risk_details = policy.risk_details or {}
        expected_loss_ratio = risk_details.get('expected_loss_ratio', 0.7)
        
        return expected_loss_ratio > 1.0
    
    async def _assess_onerousness(
        self,
        db: AsyncSession,
        policies: List[Policy],
        assessment_date: date
    ) -> OnerousFlag:
        
        total_expected_premiums = 0
        total_expected_claims = 0
        total_expected_expenses = 0
        
        for policy in policies:
            cashflows = await db.execute(
                select(Cashflow).where(
                    Cashflow.policy_id == policy.id
                )
            )
            cashflows = cashflows.scalars().all()
            
            for cf in cashflows:
                if cf.cashflow_type.value == "premium":
                    total_expected_premiums += float(cf.amount)
                elif cf.cashflow_type.value in ["claim", "expense"]:
                    if cf.cashflow_type.value == "claim":
                        total_expected_claims += float(cf.amount)
                    else:
                        total_expected_expenses += float(cf.amount)
        
        if total_expected_premiums == 0:
            return OnerousFlag.NON_ONEROUS
        
        total_outflows = total_expected_claims + total_expected_expenses
        loss_ratio = total_outflows / total_expected_premiums
        
        if loss_ratio > 1.2:
            return OnerousFlag.LOSS_MAKING
        elif loss_ratio > 1.0:
            return OnerousFlag.ONEROUS
        else:
            return OnerousFlag.NON_ONEROUS
    
    async def _get_locked_in_assumptions(
        self,
        db: AsyncSession,
        policies: List[Policy],
        assessment_date: date
    ) -> Dict:
        
        return {
            "discount_rate": 0.05,
            "expense_ratio": 0.15,
            "lapse_rate": 0.05,
            "mortality_table": "GHA_2020",
            "morbidity_factor": 1.0,
            "assessment_date": assessment_date.isoformat(),
            "policies_count": len(policies)
        }
    
    async def reassess_groups(
        self,
        db: AsyncSession,
        group_ids: List[str],
        assessment_date: date
    ) -> List[ContractGroup]:
        
        updated_groups = []
        
        for group_id in group_ids:
            group = await db.get(ContractGroup, group_id)
            if not group:
                continue
            
            policies = await db.execute(
                select(Policy).where(
                    Policy.contract_group_id == group_id
                )
            )
            policies = policies.scalars().all()
            
            new_onerous_flag = await self._assess_onerousness(
                db, policies, assessment_date
            )
            
            if new_onerous_flag != group.onerous_flag:
                logger.info(
                    f"Group {group.group_code} onerousness changed from "
                    f"{group.onerous_flag} to {new_onerous_flag}"
                )
                group.onerous_flag = new_onerous_flag
                group.current_assumptions = await self._get_locked_in_assumptions(
                    db, policies, assessment_date
                )
                updated_groups.append(group)
        
        if updated_groups:
            await db.commit()
        
        return updated_groups