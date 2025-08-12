from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.db.base import BaseModel

class User(BaseModel):
    __tablename__ = "users"
    
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    
    hashed_password = Column(String(255), nullable=False)
    
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    
    last_login = Column(DateTime(timezone=True))
    last_password_change = Column(DateTime(timezone=True))
    
    password_reset_token = Column(String(255))
    password_reset_expiry = Column(DateTime(timezone=True))
    
    verification_token = Column(String(255))
    verification_expiry = Column(DateTime(timezone=True))
    
    two_factor_enabled = Column(Boolean, default=False)
    two_factor_secret = Column(String(255))
    
    failed_login_attempts = Column(String(10), default="0")
    locked_until = Column(DateTime(timezone=True))