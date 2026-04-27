"""Authentication endpoints — register, login, profile, preferences."""

import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User, UserPreferences
from app.schemas.user import (
    TokenResponse,
    UserCreate,
    UserLogin,
    UserPreferencesResponse,
    UserPreferencesUpdate,
    UserResponse,
)

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    existing = db.query(User).filter(
        (User.email == user_data.email) | (User.username == user_data.username)
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already registered",
        )

    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Create default preferences
    prefs = UserPreferences(user_id=user.id)
    db.add(prefs)
    db.commit()

    token = create_access_token(data={"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=TokenResponse)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """Login and get JWT token."""
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token(data={"sub": str(user.id)})
    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile."""
    return UserResponse.model_validate(current_user)


@router.put("/preferences", response_model=UserPreferencesResponse)
def update_preferences(
    prefs_data: UserPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user personalization preferences."""
    prefs = (
        db.query(UserPreferences)
        .filter(UserPreferences.user_id == current_user.id)
        .first()
    )
    if not prefs:
        prefs = UserPreferences(user_id=current_user.id)
        db.add(prefs)

    update_data = prefs_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field in ("preferred_platforms", "brand_keywords") and isinstance(value, list):
            setattr(prefs, field, json.dumps(value))
        else:
            setattr(prefs, field, value)

    db.commit()
    db.refresh(prefs)

    # Build response
    response_data = {
        "niche": prefs.niche,
        "audience_type": prefs.audience_type,
        "tone": prefs.tone,
        "preferred_platforms": (
            json.loads(prefs.preferred_platforms)
            if prefs.preferred_platforms
            else None
        ),
        "preferred_clip_duration": prefs.preferred_clip_duration,
        "hook_style": prefs.hook_style,
        "brand_keywords": json.loads(prefs.brand_keywords) if prefs.brand_keywords else None,
    }
    return UserPreferencesResponse(**response_data)
