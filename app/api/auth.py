from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi import Request
from app.core.limiter import limiter
from fastapi.security import OAuth2PasswordRequestForm
from app.db.session import get_db
from app.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    CustomerLogin,
    TokenResponse
)

from app.services.customer_service import (
    register_customer,
    login_customer
)
from app.core.dependencies import get_current_customer
from app.models.customer import Customer

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED
)
def register(data: CustomerCreate, db: Session = Depends(get_db)):

    customer = register_customer(data, db)

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    return customer


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login(
    request:Request,
    data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    token = login_customer(data.username, data.password, db)

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "access_token": token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=CustomerResponse)
def get_my_profile(
    customer: Customer = Depends(get_current_customer)
):
    return customer