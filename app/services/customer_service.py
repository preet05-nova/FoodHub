from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate
from app.core.security import hash_password


def register_customer(data: CustomerCreate, db: Session):
    existing_customer = (
        db.query(Customer)
        .filter(Customer.email == data.email)
        .first()
    )

    if existing_customer:
        return None

    customer = Customer(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        phone_number=data.phone_number
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer

from app.core.security import verify_password, create_access_token

def login_customer(email: str, password: str, db: Session):

    customer = (
        db.query(Customer)
        .filter(Customer.email == email)
        .first()
    )

    if not customer or not verify_password(
        password, customer.password_hash
    ):
        return None

    if not customer.is_active:
        return None

    token = create_access_token(customer.customer_id)

    return token
