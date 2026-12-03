
from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth import UserRegister
from app.core.security import hash_password, verify_password
from datetime import datetime, timezone

from jose import jwt

from app.core.config import settings
from app.models import RevokedToken

def register_user(db: Session, user_data: UserRegister) -> User:
    existing_user = db.query(User).filter(
        func.lower(User.email) == user_data.email.casefold()
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered."
        )

    user = User(
        full_name=user_data.full_name,
        email=user_data.email.casefold(),
        hashed_password=hash_password(user_data.password)
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    except Exception:
        db.rollback()
        raise


def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User:
    user = db.query(User).filter(
        func.lower(User.email) == email.casefold()
    ).first()

    if not user or not verify_password(
        password, user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive."
        )

    return user

def revoke_access_token(db: Session, token: str, user: User):
    payload = jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )

    jti = payload["jti"]

    existing = db.query(RevokedToken).filter(
        RevokedToken.jti == jti
    ).first()

    if existing:
        return

    expires_at = datetime.fromtimestamp(
        payload["exp"],
        tz=timezone.utc
    ).replace(tzinfo=None)

    revoked_token = RevokedToken(
        jti=jti,
        user_id=user.id,
        expires_at=expires_at
    )

    try:
        db.add(revoked_token)
        db.commit()
    except Exception:
        db.rollback()
        raise
