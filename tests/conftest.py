import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app as fastapi_app
from app.db.session import database_url, get_db
from app.db.base import Base

from app.models.customer import Customer
from app.core.security import hash_password

from app.models.menu_item import MenuItem
from app.models.category import Category

from app.models.cart import Cart
from app.models.cart_item import CartItem

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.payment import Payment
from app.models.delivery import Delivery
from app.core.limiter import limiter

# Import models so SQLAlchemy registers all tables
import app.models


TEST_DATABASE_URL = database_url.set(database="foodhub_test")

test_engine = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autocommit=False,
    autoflush=False
)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db

    original_limiter_enabled = limiter.enabled
    limiter.enabled = False

    try:
        with TestClient(fastapi_app) as test_client:
            yield test_client
    finally:
        limiter.enabled = original_limiter_enabled
        fastapi_app.dependency_overrides.clear()

@pytest.fixture
def admin_customer():
    db = TestingSessionLocal()

    admin = Customer(
        name="Test Admin",
        email="admin_test@example.com",
        password_hash=hash_password("Admin@12345"),
        phone_number="9876543211",
        role="admin"
    )

    db.add(admin)
    db.commit()

    credentials = {
        "email": admin.email,
        "password": "Admin@12345"
    }

    yield credentials

    db.delete(admin)
    db.commit()
    db.close()

@pytest.fixture
def registered_customer():
    db = TestingSessionLocal()

    customer = Customer(
        name="Test Customer",
        email="customer_test@example.com",
        password_hash=hash_password("Customer@123"),
        phone_number="9876543212",
        role="customer"
    )

    db.add(customer)
    db.commit()

    credentials = {
        "email": customer.email,
        "password": "Customer@123"
    }

    yield credentials

        # Find this customer's orders
    customer_order_ids = db.query(Order.order_id).filter(
        Order.customer_id == customer.customer_id
    ).all()

    customer_order_ids = [row[0] for row in customer_order_ids]

    if customer_order_ids:
        db.query(OrderItem).filter(
            OrderItem.order_id.in_(customer_order_ids)
        ).delete(synchronize_session=False)

        db.query(Payment).filter(
            Payment.order_id.in_(customer_order_ids)
        ).delete(synchronize_session=False)

        db.query(Delivery).filter(
            Delivery.order_id.in_(customer_order_ids)
        ).delete(synchronize_session=False)

        db.query(Order).filter(
            Order.order_id.in_(customer_order_ids)
        ).delete(synchronize_session=False)

        # Delete cart items belonging to this customer's cart
    db.query(CartItem).filter(
        CartItem.cart_id.in_(
            db.query(Cart.cart_id).filter(
                Cart.customer_id == customer.customer_id
            )
        )
    ).delete(synchronize_session=False)

    # Delete the customer's cart
    db.query(Cart).filter(
        Cart.customer_id == customer.customer_id
    ).delete(synchronize_session=False)

    # Delete the customer
    db.delete(customer)
    db.commit()
    db.close()

@pytest.fixture
def menu_data():
    db = TestingSessionLocal()

    category = Category(category_name="Test Category")
    db.add(category)
    db.commit()
    db.refresh(category)

    items = [
        MenuItem(
            name="Chicken Biryani",
            price=250,
            available=True,
            category_id=category.category_id
        ),
        MenuItem(
            name="Veg Biryani",
            price=200,
            available=True,
            category_id=category.category_id
        ),
        MenuItem(
            name="Chicken Fried Rice",
            price=180,
            available=True,
            category_id=category.category_id
        )
    ]

    db.add_all(items)
    db.commit()
    category_id = category.category_id

    yield {
    "category_id": category_id,
    "item_id": items[0].item_id
    }
        # Delete order items
    db.query(OrderItem).filter(
        OrderItem.item_id.in_(
            db.query(MenuItem.item_id).filter(
                MenuItem.category_id == category_id
            )
        )
    ).delete(synchronize_session=False)

    # Delete cart items
    db.query(CartItem).filter(
        CartItem.item_id.in_(
            db.query(MenuItem.item_id).filter(
                MenuItem.category_id == category_id
            )
        )
    ).delete(synchronize_session=False)

    # Delete menu items
    db.query(MenuItem).filter(
        MenuItem.category_id == category_id
    ).delete(synchronize_session=False)

    # Delete category
    db.delete(category)
    db.commit()
    db.close()