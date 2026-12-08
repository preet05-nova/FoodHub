from app.db.session import engine
from app.db.base import Base
from app.models import Customer, Category, MenuItem, Cart, CartItem,Order,OrderItem,Payment,Delivery

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")