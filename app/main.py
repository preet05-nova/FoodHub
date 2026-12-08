
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.core.config import settings
from app.core.logger import logger
from app.core.dependencies import require_role
from app.db.session import engine

from app.api.auth import router as auth_router
from app.api.category import router as category_router
from app.api.menu import router as menu_router, public_router
from app.api.cart import router as cart_router
from app.api.order import router as order_router, admin_router
from app.api.payment import router as payment_router
from app.api.deliveries import router as delivery_router

from app.core.limiter import limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler


# 1. Create FastAPI application
app = FastAPI(
    title="FoodHub API",
    description="Online Food Ordering Backend",
    version="1.0.0",
    debug=settings.DEBUG
)
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)
app.add_middleware(SlowAPIMiddleware)

# 2. Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in settings.ALLOWED_ORIGINS.split(",")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 3. Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):
    logger.exception(
        "Unexpected error occurred on %s %s",
        request.method,
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# 4. Basic endpoints
@app.get("/")
def home():
    return {"message": "Welcome to FoodHub API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        logger.info("Database connection successful")
        return {"database": "connected"}

    except Exception:
        logger.exception("Database connection failed")

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


@app.get("/ready")
def readiness_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"status": "ready"}

    except Exception:
        logger.exception("Readiness check failed")

        raise HTTPException(
            status_code=503,
            detail="Service unavailable"
        )


# 5. Admin dashboard
@app.get("/admin/dashboard")
def admin_dashboard(
    customer=Depends(require_role("admin"))
):
    return {
        "message": "Welcome to Admin Dashboard",
        "admin": customer.name
    }


# 6. Register API routers
app.include_router(auth_router)
app.include_router(category_router)
app.include_router(menu_router)
app.include_router(public_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(admin_router)
app.include_router(payment_router)
app.include_router(delivery_router)


logger.info("FoodHub application initialized")
