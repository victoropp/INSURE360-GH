from sqlalchemy import Column, String, Enum, Numeric, Date, ForeignKey, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import BaseModel
import enum

class EmployeeStatus(str, enum.Enum):
    ACTIVE = "active"
    ON_LEAVE = "on_leave"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"
    RETIRED = "retired"

class EmployeeType(str, enum.Enum):
    PERMANENT = "permanent"
    CONTRACT = "contract"
    TEMPORARY = "temporary"
    INTERN = "intern"
    CONSULTANT = "consultant"

class Employee(BaseModel):
    __tablename__ = "employees"
    
    employee_number = Column(String(50), unique=True, nullable=False)
    
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    middle_name = Column(String(100))
    
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(50))
    mobile = Column(String(50))
    
    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id"))
    department = Column(String(100))
    division = Column(String(100))
    
    manager_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    
    status = Column(Enum(EmployeeStatus), default=EmployeeStatus.ACTIVE)
    employee_type = Column(Enum(EmployeeType), default=EmployeeType.PERMANENT)
    
    start_date = Column(Date, nullable=False)
    end_date = Column(Date)
    
    birth_date = Column(Date)
    gender = Column(String(10))
    nationality = Column(String(50))
    
    national_id = Column(String(50))
    passport_number = Column(String(50))
    tax_number = Column(String(50))
    social_security_number = Column(String(50))
    
    bank_account = Column(String(50))
    bank_name = Column(String(100))
    
    salary_grade = Column(String(20))
    base_salary = Column(Numeric(15, 2))
    
    competencies = Column(JSON, default=[])
    certifications = Column(JSON, default=[])
    training_records = Column(JSON, default=[])
    
    is_underwriter = Column(Boolean, default=False)
    is_actuary = Column(Boolean, default=False)
    is_claims_adjuster = Column(Boolean, default=False)
    
    underwriting_limit = Column(Numeric(15, 2))
    claims_limit = Column(Numeric(15, 2))
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    meta_data = Column(JSON, default={})
    
    role = relationship("Role", back_populates="employees")
    manager = relationship("Employee", remote_side="Employee.id")

class Role(BaseModel):
    __tablename__ = "roles"
    
    role_code = Column(String(50), unique=True, nullable=False)
    role_name = Column(String(255), nullable=False)
    description = Column(String(1000))
    
    department = Column(String(100))
    
    permissions = Column(JSON, default=[])
    
    approval_limits = Column(JSON, default={})
    
    is_active = Column(Boolean, default=True)
    
    meta_data = Column(JSON, default={})
    
    employees = relationship("Employee", back_populates="role")