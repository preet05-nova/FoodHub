from sqlalchemy.orm import Session

from app.models.category import Category
from app.schemas.menu import CategoryCreate

def create_category(data: CategoryCreate, db: Session):
    
    existing_category = (
        db.query(Category)
        .filter(Category.category_name == data.category_name)
        .first()
    )

    if existing_category:
        return None
    
    category = Category(
        category_name=data.category_name,
        
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return category
