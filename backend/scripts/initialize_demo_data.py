"""
Initialize database with comprehensive demo data for testing
"""
import asyncio
import random
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import List
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.db.base import Base
from app.models.party import Party, PartyType
from app.models.product import Product, LineOfBusiness, IFRS17Model
from app.models.policy import Policy, PolicyStatus
from app.models.contract_group import ContractGroup, OnerousFlag, AggregationBasis
from app.models.cashflow import Cashflow, CashflowType
from app.models.operations import Quote, QuoteStatus, Claim, ClaimStatus, Reserve
from app.models.user import User
from app.models.hr import Employee, Role, EmployeeStatus
from app.models.portfolio import Portfolio

# Database URL - update as needed
DATABASE_URL = "postgresql+asyncpg://insure360:insure360_password@localhost:5432/insure360_db"

# Create engine
engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

async def create_tables():
    """Create all database tables"""
    async with engine.begin() as conn:
        # Drop all tables first for clean slate
        await conn.run_sync(Base.metadata.drop_all)
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    print("[OK] Database tables created successfully")

async def create_users(db: AsyncSession) -> List[User]:
    """Create demo user accounts"""
    users = [
        User(
            username="admin",
            email="admin@insure360.gh",
            hashed_password="$2b$12$KIXxPfJ6HEsGqGxHqHZcA.kmqEiKwqXZJxHZfKxvjFTqD4xvxHX7e",  # password: admin123
            is_active=True,
            is_superuser=True,
            is_verified=True
        ),
        User(
            username="underwriter",
            email="underwriter@insure360.gh",
            hashed_password="$2b$12$KIXxPfJ6HEsGqGxHqHZcA.kmqEiKwqXZJxHZfKxvjFTqD4xvxHX7e",  # password: admin123
            is_active=True,
            is_superuser=False,
            is_verified=True
        ),
        User(
            username="claims_officer",
            email="claims@insure360.gh",
            hashed_password="$2b$12$KIXxPfJ6HEsGqGxHqHZcA.kmqEiKwqXZJxHZfKxvjFTqD4xvxHX7e",  # password: admin123
            is_active=True,
            is_superuser=False,
            is_verified=True
        ),
        User(
            username="actuary",
            email="actuary@insure360.gh",
            hashed_password="$2b$12$KIXxPfJ6HEsGqGxHqHZcA.kmqEiKwqXZJxHZfKxvjFTqD4xvxHX7e",  # password: admin123
            is_active=True,
            is_superuser=False,
            is_verified=True
        )
    ]
    
    for user in users:
        db.add(user)
    await db.commit()
    
    print(f"[OK] Created {len(users)} user accounts")
    print("   Username: admin, Password: admin123")
    print("   Username: underwriter, Password: admin123")
    print("   Username: claims_officer, Password: admin123")
    print("   Username: actuary, Password: admin123")
    
    return users

async def create_parties(db: AsyncSession) -> List[Party]:
    """Create demo parties (customers, agents, brokers)"""
    parties = []
    
    # Individual customers
    customer_names = [
        ("Kwame", "Mensah"), ("Ama", "Osei"), ("Kofi", "Asante"),
        ("Akosua", "Boateng"), ("Yaw", "Owusu"), ("Efua", "Amoah"),
        ("Kwesi", "Darko"), ("Abena", "Frimpong"), ("Kweku", "Agyeman"),
        ("Adwoa", "Nyarko")
    ]
    
    for first, last in customer_names:
        party = Party(
            party_type=PartyType.INDIVIDUAL,
            name=f"{first} {last}",
            email=f"{first.lower()}.{last.lower()}@email.com",
            phone=f"+233{random.randint(200000000, 599999999)}",
            mobile=f"+233{random.randint(200000000, 599999999)}",
            address_line1=f"{random.randint(1, 999)} {random.choice(['Independence', 'Liberation', 'Freedom', 'Unity'])} Avenue",
            city=random.choice(["Accra", "Kumasi", "Takoradi", "Tamale", "Cape Coast"]),
            region=random.choice(["Greater Accra", "Ashanti", "Western", "Northern", "Central"]),
            country="GH",
            is_active=True,
            kyc_status="verified",
            risk_rating=random.choice(["low", "medium", "high"])
        )
        parties.append(party)
        db.add(party)
    
    # Corporate customers
    corporate_names = [
        "Ghana Oil Company Ltd", "Ashanti Gold Corporation", "Volta Textiles Ghana",
        "Accra Motors Ltd", "Golden Star Resources"
    ]
    
    for corp_name in corporate_names:
        party = Party(
            party_type=PartyType.CORPORATE,
            name=corp_name,
            legal_name=corp_name,
            tax_id=f"GH{random.randint(100000000, 999999999)}",
            registration_number=f"RC{random.randint(10000, 99999)}",
            email=f"info@{corp_name.lower().replace(' ', '').replace('ltd', '')}.gh",
            phone=f"+233{random.randint(300000000, 399999999)}",
            address_line1=f"{random.randint(1, 99)} Business District",
            city="Accra",
            region="Greater Accra",
            country="GH",
            is_active=True,
            kyc_status="verified",
            risk_rating="medium"
        )
        parties.append(party)
        db.add(party)
    
    # Agents and Brokers
    for i in range(5):
        agent = Party(
            party_type=PartyType.AGENT,
            name=f"Agent {i+1}",
            email=f"agent{i+1}@insure360.gh",
            phone=f"+233{random.randint(200000000, 299999999)}",
            is_active=True
        )
        parties.append(agent)
        db.add(agent)
    
    await db.commit()
    print(f"[OK] Created {len(parties)} parties (customers, agents, brokers)")
    return parties

async def create_products(db: AsyncSession) -> List[Product]:
    """Create insurance products"""
    products = [
        Product(
            code="MOTOR-COMP-001",
            name="Motor Comprehensive Insurance",
            description="Full coverage for private and commercial vehicles",
            line_of_business=LineOfBusiness.MOTOR,
            ifrs17_model=IFRS17Model.PAA,
            version=1,
            is_active=True,
            min_sum_insured=Decimal("5000"),
            max_sum_insured=Decimal("500000"),
            min_premium=Decimal("500"),
            pricing_rules={
                "base_rate": 0.05,
                "factors": {
                    "vehicle_age": {"0-3": 1.0, "4-7": 1.1, "8+": 1.3},
                    "driver_age": {"18-25": 1.5, "26-65": 1.0, "65+": 1.2}
                }
            },
            commission_rate=Decimal("0.15"),
            tax_rate=Decimal("0.125")
        ),
        Product(
            code="MOTOR-TPO-001",
            name="Motor Third Party Only",
            description="Third party liability coverage",
            line_of_business=LineOfBusiness.MOTOR,
            ifrs17_model=IFRS17Model.PAA,
            version=1,
            is_active=True,
            min_sum_insured=Decimal("1000"),
            max_sum_insured=Decimal("100000"),
            min_premium=Decimal("200"),
            pricing_rules={"base_rate": 0.02},
            commission_rate=Decimal("0.10"),
            tax_rate=Decimal("0.125")
        ),
        Product(
            code="PROP-FIRE-001",
            name="Property Fire Insurance",
            description="Fire and allied perils coverage for properties",
            line_of_business=LineOfBusiness.PROPERTY,
            ifrs17_model=IFRS17Model.PAA,
            version=1,
            is_active=True,
            min_sum_insured=Decimal("50000"),
            max_sum_insured=Decimal("10000000"),
            min_premium=Decimal("1000"),
            pricing_rules={"base_rate": 0.002},
            commission_rate=Decimal("0.15"),
            tax_rate=Decimal("0.125")
        ),
        Product(
            code="HEALTH-IND-001",
            name="Individual Health Insurance",
            description="Comprehensive health coverage for individuals",
            line_of_business=LineOfBusiness.HEALTH,
            ifrs17_model=IFRS17Model.GMM,
            version=1,
            is_active=True,
            min_sum_insured=Decimal("10000"),
            max_sum_insured=Decimal("200000"),
            min_premium=Decimal("1000"),
            pricing_rules={"base_rate": 0.08},
            commission_rate=Decimal("0.10"),
            tax_rate=Decimal("0.05"),
            requires_medical=True
        ),
        Product(
            code="LIFE-TERM-001",
            name="Term Life Insurance",
            description="Term life coverage with death benefits",
            line_of_business=LineOfBusiness.LIFE,
            ifrs17_model=IFRS17Model.GMM,
            version=1,
            is_active=True,
            min_sum_insured=Decimal("50000"),
            max_sum_insured=Decimal("5000000"),
            min_premium=Decimal("500"),
            pricing_rules={"base_rate": 0.001},
            commission_rate=Decimal("0.20"),
            tax_rate=Decimal("0.05")
        )
    ]
    
    for product in products:
        db.add(product)
    await db.commit()
    
    print(f"[OK] Created {len(products)} insurance products")
    return products

async def create_portfolios(db: AsyncSession) -> List[Portfolio]:
    """Create portfolios for grouping"""
    portfolios = [
        Portfolio(
            portfolio_code="MOTOR-2024",
            portfolio_name="Motor Insurance Portfolio 2024",
            description="All motor insurance contracts for 2024",
            line_of_business="motor",
            is_active=True,
            ifrs17_model="PAA"
        ),
        Portfolio(
            portfolio_code="PROPERTY-2024",
            portfolio_name="Property Insurance Portfolio 2024",
            description="All property insurance contracts for 2024",
            line_of_business="property",
            is_active=True,
            ifrs17_model="PAA"
        ),
        Portfolio(
            portfolio_code="LIFE-2024",
            portfolio_name="Life Insurance Portfolio 2024",
            description="All life insurance contracts for 2024",
            line_of_business="life",
            is_active=True,
            ifrs17_model="GMM"
        ),
        Portfolio(
            portfolio_code="HEALTH-2024",
            portfolio_name="Health Insurance Portfolio 2024",
            description="All health insurance contracts for 2024",
            line_of_business="health",
            is_active=True,
            ifrs17_model="GMM"
        )
    ]
    
    for portfolio in portfolios:
        db.add(portfolio)
    await db.commit()
    
    print(f"[OK] Created {len(portfolios)} portfolios")
    return portfolios

async def create_policies(db: AsyncSession, parties: List[Party], products: List[Product]) -> List[Policy]:
    """Create demo policies"""
    policies = []
    policy_counter = 1
    
    customers = [p for p in parties if p.party_type in [PartyType.INDIVIDUAL, PartyType.CORPORATE]]
    agents = [p for p in parties if p.party_type == PartyType.AGENT]
    
    for customer in customers[:8]:  # Create policies for first 8 customers
        for product in products[:3]:  # Use first 3 products
            policy = Policy(
                policy_number=f"POL-2024-{policy_counter:06d}",
                product_id=product.id,
                policyholder_id=customer.id,
                agent_id=random.choice(agents).id if agents else None,
                inception_date=date(2024, random.randint(1, 6), 1),
                expiry_date=date(2025, random.randint(1, 6), 1),
                effective_date=date(2024, random.randint(1, 6), 1),
                status=PolicyStatus.ACTIVE,
                sum_insured=Decimal(random.randint(50000, 200000)),
                premium=Decimal(random.randint(2000, 10000)),
                tax_amount=Decimal(random.randint(200, 1000)),
                commission_amount=Decimal(random.randint(300, 1500)),
                payment_frequency=random.choice(["annual", "semi-annual", "quarterly", "monthly"]),
                payment_method=random.choice(["bank_transfer", "mobile_money", "cash", "card"]),
                risk_details={
                    "risk_score": random.uniform(0.5, 1.5),
                    "location": random.choice(["urban", "suburban", "rural"]),
                    "claims_history": random.randint(0, 3)
                }
            )
            policies.append(policy)
            db.add(policy)
            policy_counter += 1
    
    await db.commit()
    print(f"[OK] Created {len(policies)} policies")
    return policies

async def create_contract_groups(db: AsyncSession, policies: List[Policy], portfolios: List[Portfolio]) -> List[ContractGroup]:
    """Create contract groups for IFRS17"""
    groups = []
    
    # Group policies by product and year
    policy_groups = {}
    for policy in policies:
        key = f"{policy.product_id}_{policy.inception_date.year}"
        if key not in policy_groups:
            policy_groups[key] = []
        policy_groups[key].append(policy)
    
    group_counter = 1
    for key, group_policies in policy_groups.items():
        product_id = group_policies[0].product_id
        year = group_policies[0].inception_date.year
        
        # Determine onerousness
        avg_loss_ratio = sum(p.risk_details.get("risk_score", 1.0) for p in group_policies) / len(group_policies)
        if avg_loss_ratio > 1.2:
            onerous_flag = OnerousFlag.LOSS_MAKING
        elif avg_loss_ratio > 1.0:
            onerous_flag = OnerousFlag.ONEROUS
        else:
            onerous_flag = OnerousFlag.NON_ONEROUS
        
        group = ContractGroup(
            group_code=f"GRP-{year}-{group_counter:04d}",
            portfolio_id=portfolios[0].id,  # Use first portfolio for simplicity
            annual_cohort_year=year,
            inception_period=f"{year}-Q1",
            onerous_flag=onerous_flag,
            aggregation_basis=AggregationBasis.ANNUAL_COHORT,
            ifrs17_model="PAA",
            coverage_units_method="sum_insured",
            total_coverage_units={
                "2024": sum(float(p.sum_insured) for p in group_policies)
            },
            locked_in_assumptions={
                "discount_rate": 0.05,
                "expense_ratio": 0.15,
                "lapse_rate": 0.05,
                "expected_loss_ratio": float(avg_loss_ratio)
            },
            is_closed=False
        )
        groups.append(group)
        db.add(group)
        
        # Update policies with group assignment
        for policy in group_policies:
            policy.contract_group_id = group.id
        
        group_counter += 1
    
    await db.commit()
    print(f"[OK] Created {len(groups)} contract groups")
    return groups

async def create_cashflows(db: AsyncSession, policies: List[Policy]) -> List[Cashflow]:
    """Create cashflows for policies"""
    cashflows = []
    
    for policy in policies[:10]:  # Create cashflows for first 10 policies
        # Premium cashflows (monthly)
        months_count = 12
        monthly_premium = policy.premium / 12
        
        for month in range(months_count):
            cf_date = policy.inception_date + timedelta(days=30 * month)
            cf = Cashflow(
                policy_id=policy.id,
                contract_group_id=policy.contract_group_id,
                cashflow_date=cf_date,
                cashflow_type=CashflowType.PREMIUM,
                amount=monthly_premium,
                currency="GHS",
                period_year=cf_date.year,
                period_month=cf_date.month,
                is_actual="estimated",
                source_system="policy_admin"
            )
            cashflows.append(cf)
            db.add(cf)
        
        # Expected claims (quarterly)
        expected_claim_amount = policy.sum_insured * 0.02  # 2% expected claims
        for quarter in range(4):
            cf_date = policy.inception_date + timedelta(days=90 * quarter)
            cf = Cashflow(
                policy_id=policy.id,
                contract_group_id=policy.contract_group_id,
                cashflow_date=cf_date,
                cashflow_type=CashflowType.CLAIM,
                amount=expected_claim_amount,
                currency="GHS",
                period_year=cf_date.year,
                period_month=cf_date.month,
                is_actual="estimated",
                source_system="actuarial"
            )
            cashflows.append(cf)
            db.add(cf)
        
        # Expense cashflows (monthly)
        monthly_expense = policy.premium * Decimal("0.15") / 12
        for month in range(months_count):
            cf_date = policy.inception_date + timedelta(days=30 * month)
            cf = Cashflow(
                policy_id=policy.id,
                contract_group_id=policy.contract_group_id,
                cashflow_date=cf_date,
                cashflow_type=CashflowType.EXPENSE,
                amount=monthly_expense,
                currency="GHS",
                period_year=cf_date.year,
                period_month=cf_date.month,
                is_actual="estimated",
                source_system="finance"
            )
            cashflows.append(cf)
            db.add(cf)
    
    await db.commit()
    print(f"[OK] Created {len(cashflows)} cashflows")
    return cashflows

async def create_quotes(db: AsyncSession, parties: List[Party], products: List[Product]) -> List[Quote]:
    """Create demo quotes"""
    quotes = []
    quote_counter = 1
    
    customers = [p for p in parties if p.party_type == PartyType.INDIVIDUAL]
    
    for customer in customers[:5]:
        for product in products[:2]:
            quote = Quote(
                quote_number=f"QT-2024-{quote_counter:06d}",
                product_id=product.id,
                party_id=customer.id,
                status=random.choice([QuoteStatus.DRAFT, QuoteStatus.SUBMITTED, QuoteStatus.APPROVED]),
                sum_insured=Decimal(random.randint(30000, 150000)),
                premium_indicative=Decimal(random.randint(1500, 7500)),
                premium_final=Decimal(random.randint(1500, 7500)),
                valid_from=date.today(),
                valid_until=date.today() + timedelta(days=30),
                risk_details={
                    "risk_assessment": "standard",
                    "discount_applied": random.uniform(0, 0.1)
                },
                rating_factors={
                    "age_factor": 1.0,
                    "location_factor": 1.1,
                    "history_factor": 0.9
                }
            )
            quotes.append(quote)
            db.add(quote)
            quote_counter += 1
    
    await db.commit()
    print(f"[OK] Created {len(quotes)} quotes")
    return quotes

async def create_claims(db: AsyncSession, policies: List[Policy], parties: List[Party]) -> List[Claim]:
    """Create demo claims"""
    claims = []
    claim_counter = 1
    
    # Create claims for some policies
    for policy in policies[:5]:
        claim = Claim(
            claim_number=f"CLM-2024-{claim_counter:06d}",
            policy_id=policy.id,
            claimant_id=policy.policyholder_id,
            status=random.choice([ClaimStatus.REGISTERED, ClaimStatus.UNDER_INVESTIGATION, ClaimStatus.APPROVED]),
            loss_date=date.today() - timedelta(days=random.randint(1, 30)),
            notification_date=date.today() - timedelta(days=random.randint(1, 15)),
            description=random.choice([
                "Vehicle collision damage",
                "Property fire damage",
                "Medical treatment expenses",
                "Theft of insured items"
            ]),
            cause_of_loss=random.choice(["accident", "fire", "theft", "natural_disaster"]),
            location=random.choice(["Accra", "Kumasi", "Takoradi"]),
            claimed_amount=Decimal(random.randint(5000, 50000)),
            approved_amount=Decimal(random.randint(3000, 40000)),
            paid_amount=Decimal(0),
            excess_amount=Decimal(random.randint(500, 2000)),
            fraud_indicator="false",
            fraud_score=Decimal(random.uniform(0.1, 0.3))
        )
        claims.append(claim)
        db.add(claim)
        
        # Create reserve for the claim
        reserve = Reserve(
            claim_id=claim.id,
            reserve_type="initial",
            amount=claim.claimed_amount * Decimal("0.8"),
            currency="GHS",
            effective_date=claim.notification_date,
            basis="actuarial_estimate",
            confidence_level=Decimal("75")
        )
        db.add(reserve)
        
        claim_counter += 1
    
    await db.commit()
    print(f"[OK] Created {len(claims)} claims with reserves")
    return claims

async def create_employees_and_roles(db: AsyncSession, users: List[User]) -> List[Employee]:
    """Create employees and roles"""
    
    # Create roles
    roles = [
        Role(
            role_code="CEO",
            role_name="Chief Executive Officer",
            description="Head of the organization",
            department="Executive",
            permissions=["all"],
            is_active=True
        ),
        Role(
            role_code="CTO",
            role_name="Chief Technology Officer",
            description="Head of Technology",
            department="Technology",
            permissions=["system_admin", "tech_management"],
            is_active=True
        ),
        Role(
            role_code="UW_MGR",
            role_name="Underwriting Manager",
            description="Head of Underwriting",
            department="Underwriting",
            permissions=["underwriting", "policy_approval"],
            approval_limits={"max_sum_insured": 1000000},
            is_active=True
        ),
        Role(
            role_code="CLM_MGR",
            role_name="Claims Manager",
            description="Head of Claims",
            department="Claims",
            permissions=["claims_management", "claims_approval"],
            approval_limits={"max_claim_amount": 500000},
            is_active=True
        ),
        Role(
            role_code="ACTUARY",
            role_name="Actuary",
            description="Actuarial analysis and IFRS17",
            department="Actuarial",
            permissions=["actuarial", "ifrs17", "reporting"],
            is_active=True
        )
    ]
    
    for role in roles:
        db.add(role)
    await db.commit()
    
    # Create employees
    employees = [
        Employee(
            employee_number="EMP001",
            first_name="Kwame",
            last_name="Nkrumah",
            email="kwame.nkrumah@insure360.gh",
            phone="+233244000001",
            role_id=roles[0].id,  # CEO
            department="Executive",
            status=EmployeeStatus.ACTIVE,
            start_date=date(2020, 1, 1),
            user_id=users[0].id if users else None
        ),
        Employee(
            employee_number="EMP002",
            first_name="Ama",
            last_name="Sarpong",
            email="ama.sarpong@insure360.gh",
            phone="+233244000002",
            role_id=roles[2].id,  # UW Manager
            department="Underwriting",
            status=EmployeeStatus.ACTIVE,
            start_date=date(2021, 3, 1),
            is_underwriter=True,
            underwriting_limit=Decimal("500000"),
            user_id=users[1].id if len(users) > 1 else None
        ),
        Employee(
            employee_number="EMP003",
            first_name="Kofi",
            last_name="Mensah",
            email="kofi.mensah@insure360.gh",
            phone="+233244000003",
            role_id=roles[3].id,  # Claims Manager
            department="Claims",
            status=EmployeeStatus.ACTIVE,
            start_date=date(2021, 6, 1),
            is_claims_adjuster=True,
            claims_limit=Decimal("250000"),
            user_id=users[2].id if len(users) > 2 else None
        ),
        Employee(
            employee_number="EMP004",
            first_name="Akosua",
            last_name="Adjei",
            email="akosua.adjei@insure360.gh",
            phone="+233244000004",
            role_id=roles[4].id,  # Actuary
            department="Actuarial",
            status=EmployeeStatus.ACTIVE,
            start_date=date(2022, 1, 1),
            is_actuary=True,
            certifications=["FIA", "FASSA"],
            user_id=users[3].id if len(users) > 3 else None
        )
    ]
    
    for employee in employees:
        db.add(employee)
    await db.commit()
    
    print(f"[OK] Created {len(roles)} roles and {len(employees)} employees")
    return employees

async def main():
    """Main function to initialize all demo data"""
    print("\n[START] Starting database initialization...\n")
    
    # Create tables
    await create_tables()
    
    # Initialize data
    async with AsyncSessionLocal() as db:
        try:
            # Create base data
            users = await create_users(db)
            parties = await create_parties(db)
            products = await create_products(db)
            portfolios = await create_portfolios(db)
            
            # Create transactional data
            policies = await create_policies(db, parties, products)
            contract_groups = await create_contract_groups(db, policies, portfolios)
            cashflows = await create_cashflows(db, policies)
            quotes = await create_quotes(db, parties, products)
            claims = await create_claims(db, policies, parties)
            
            # Create organizational data
            employees = await create_employees_and_roles(db, users)
            
            print("\n" + "="*50)
            print("[OK] DATABASE INITIALIZATION COMPLETE!")
            print("="*50)
            print("\n📊 Summary:")
            print(f"  - Users: {len(users)}")
            print(f"  - Parties: {len(parties)}")
            print(f"  - Products: {len(products)}")
            print(f"  - Policies: {len(policies)}")
            print(f"  - Contract Groups: {len(contract_groups)}")
            print(f"  - Cashflows: {len(cashflows)}")
            print(f"  - Quotes: {len(quotes)}")
            print(f"  - Claims: {len(claims)}")
            print(f"  - Employees: {len(employees)}")
            
            print("\n[LOGIN] Login Credentials:")
            print("  Admin: username=admin, password=admin123")
            print("  Underwriter: username=underwriter, password=admin123")
            print("  Claims Officer: username=claims_officer, password=admin123")
            print("  Actuary: username=actuary, password=admin123")
            
            print("\n[ACCESS] Access Points:")
            print("  Frontend: http://localhost:3000")
            print("  API Docs: http://localhost:8000/api/v1/docs")
            print("  Database: postgresql://localhost:5432/insure360_db")
            
        except Exception as e:
            print(f"\n[ERROR] Error during initialization: {str(e)}")
            raise

if __name__ == "__main__":
    asyncio.run(main())