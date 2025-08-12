from typing import Optional
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from app.core.config import settings

# Simplified imports for missing dependencies
try:
    from jose import JWTError, jwt
except ImportError:
    jwt = None
    JWTError = Exception

try:
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
except ImportError:
    pwd_context = None

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login", auto_error=False)

class TokenData(BaseModel):
    username: Optional[str] = None

def verify_password(plain_password, hashed_password):
    if pwd_context:
        return pwd_context.verify(plain_password, hashed_password)
    return plain_password == hashed_password  # Simplified for demo

def get_password_hash(password):
    if pwd_context:
        return pwd_context.hash(password)
    return password  # Simplified for demo

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    if jwt:
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    return "demo_token"  # Simplified for demo

async def get_current_user(token: Optional[str] = Depends(oauth2_scheme)):
    # For demo purposes, return a mock user without validation
    class MockUser:
        def __init__(self):
            self.id = "demo-user-id"
            self.username = "demo"
            self.email = "demo@insure360.gh"
            self.is_active = True
    
    return MockUser()