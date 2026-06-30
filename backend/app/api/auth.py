"""Authentication routes."""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse, UserCreate, UserLogin, UserResponse
from app.utils.auth import create_access_token, get_password_hash, verify_password, verify_token

router = APIRouter()


def _create_verification_token(user_id: int) -> str:
    return create_access_token(
        data={"sub": str(user_id), "type": "email_verification"},
        expires_delta=timedelta(hours=48),
    )


def _set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="travuide_token",
        value=token,
        httponly=True,
        samesite="lax",
    )


@router.post("/signup", response_model=TokenResponse)
async def signup(
    user: UserCreate,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    existing = await db.execute(select(User).where(User.email == user.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    new_user = User(
        email=user.email,
        name=user.name,
        password_hash=get_password_hash(user.password),
        email_verified=False,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    token = create_access_token({"sub": str(new_user.id)})
    _set_auth_cookie(response, token)

    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_expiration_hours * 3600,
        user=UserResponse.model_validate(new_user),
        email_verified=False,
        verification_token=_create_verification_token(new_user.id),
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    user_credentials: UserLogin,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    result = await db.execute(select(User).where(User.email == user_credentials.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token({"sub": str(user.id)})
    _set_auth_cookie(response, token)

    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_expiration_hours * 3600,
        user=UserResponse.model_validate(user),
        email_verified=user.email_verified,
    )


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)


@router.post("/verify", response_model=TokenResponse)
async def verify_email(
    token: str,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    payload = verify_token(token)
    if not payload or payload.get("type") != "email_verification":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification token")

    result = await db.execute(select(User).where(User.id == int(payload["sub"])))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.email_verified = True
    await db.commit()
    await db.refresh(user)

    access_token = create_access_token({"sub": str(user.id)})
    _set_auth_cookie(response, access_token)

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.jwt_expiration_hours * 3600,
        user=UserResponse.model_validate(user),
        email_verified=True,
    )
