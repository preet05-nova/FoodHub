from fastapi import FastAPI

app = FastAPI(
    title="FoodHub API",
    description="Online Food Ordering Backend",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Welcome to FoodHub API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

from sqlalchemy import text
from app.db.session import engine
from fastapi import HTTPException


@app.get("/db-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {"database": "connected"}

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db


@app.get("/db-session-check")
def db_session_check(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT 1")).scalar_one()

    return {
        "database": "connected",
        "result": result
    }

from app.api.auth import router as auth_router

app.include_router(auth_router)


from fastapi import Depends
from app.core.dependencies import require_role

@app.get("/admin/dashboard")
def admin_dashboard(
    customer = Depends(require_role("admin"))
):
    return {
        "message": "Welcome to Admin Dashboard",
        "admin": customer.name
    }

from app.api.category import router as category_router

app.include_router(category_router)

from app.api.menu import router as menu_router,public_router

app.include_router(menu_router)
app.include_router(public_router)

from app.api.cart import router as cart_router

app.include_router(cart_router)

from app.api.order import router as order_router

app.include_router(order_router)

from app.api.order import admin_router 
app.include_router(admin_router)

from app.api.payment import router as payment_router

app.include_router(payment_router)

from app.api.deliveries import router as delivery_router
app.include_router(delivery_router)