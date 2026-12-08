"""
=============================================================================
SENTRA: Authentication & Analyst Identity API Router
=============================================================================
Provides:
  - POST /api/auth/register: Create a new SOC Analyst account with hashed password.
  - POST /api/auth/login: Authenticate analyst credentials and generate access token.
  - GET  /api/auth/me: Verify active session profile.
=============================================================================
"""

import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from src.api.database import get_db, User

router = APIRouter()


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    initials: str
    role: str
    token: str


def get_initials(name: str, email: str) -> str:
    parts = name.strip().split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    elif len(parts) == 1 and len(parts[0]) >= 2:
        return parts[0][:2].upper()
    elif email:
        return email[:2].upper()
    return "AN"


@router.post("/register", response_model=UserResponse)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    clean_email = req.email.strip().lower()
    clean_name = req.name.strip()

    if not clean_email or not clean_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name and Email cannot be empty."
        )

    if len(req.password) < 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 4 characters."
        )

    # Check if user already exists
    existing = db.query(User).filter(User.email == clean_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An analyst account with this email already exists. Please log in."
        )

    # Create user
    new_user = User(
        email=clean_email,
        full_name=clean_name,
        hashed_password=User.hash_password(req.password),
        role="Security Analyst"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Generate session token
    token = secrets.token_hex(24)

    return UserResponse(
        id=new_user.id,
        email=new_user.email,
        name=new_user.full_name,
        initials=get_initials(new_user.full_name, new_user.email),
        role=new_user.role,
        token=token
    )


@router.post("/login", response_model=UserResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    clean_email = req.email.strip().lower()

    user = db.query(User).filter(User.email == clean_email).first()
    if not user:
        # For seamless demo convenience: auto-register on first login if user doesn't exist
        fallback_name = clean_email.split("@")[0].replace(".", " ").title()
        user = User(
            email=clean_email,
            full_name=fallback_name,
            hashed_password=User.hash_password(req.password),
            role="Security Analyst"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        # Verify password
        if not user.verify_password(req.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials. Please check your password."
            )

    token = secrets.token_hex(24)

    return UserResponse(
        id=user.id,
        email=user.email,
        name=user.full_name,
        initials=get_initials(user.full_name, user.email),
        role=user.role,
        token=token
    )

