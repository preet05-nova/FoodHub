from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.menu_item import MenuItem
from app.schemas.menu import MenuItemCreate,MenuItemResponse,MenuItemUpdate

def create_menu_item(data: MenuItemCreate, db: Session):
    
    category = (
        db.query(Category)
        .filter(Category.category_id == data.category_id)
        .first()
    )

    if not category:
        return None
    
    menu=MenuItem(
        name=data.name,
        description =data.description,
        price=data.price,
        category_id=data.category_id
    )

    db.add(menu)
    db.commit()
    db.refresh(menu)

    return menu

def get_menu_items(
    db: Session,
    category_id: int | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int = 10
):
    query = db.query(MenuItem).filter(
        MenuItem.available == True
    )

    if category_id is not None:
        query = query.filter(
            MenuItem.category_id == category_id
        )

    if search:
        query = query.filter(
            MenuItem.name.ilike(f"%{search}%")
        )

    query = query.offset(skip).limit(limit)

    return query.all()

def update_menu_item(
    item_id: int,
    data: MenuItemUpdate,
    db: Session
):
    menu = db.query(MenuItem).filter(
        MenuItem.item_id == item_id
    ).first()

    if not menu:
        return None

    update_data = data.model_dump(exclude_unset=True)

    if "category_id" in update_data:
        category = db.query(Category).filter(
            Category.category_id == update_data["category_id"]
        ).first()

        if not category:
            return None

    for key, value in update_data.items():
        setattr(menu, key, value)

    db.commit()
    db.refresh(menu)

    return menu

def delete_menu_item(
    item_id: int,
    db: Session
):
    menu = db.query(MenuItem).filter(
        MenuItem.item_id == item_id
    ).first()

    if not menu:
        return None

    db.delete(menu)
    db.commit()

    return True