from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.menu import MenuItemCreate, MenuItemResponse,MenuItemUpdate
from app.services.menu_service import create_menu_item,get_menu_items
from app.services.menu_service import update_menu_item as update_menu_item_service
from app.services.menu_service import delete_menu_item as delete_menu_item_service
from app.core.dependencies import require_role

router = APIRouter(
    prefix="/admin/menu-items",
    tags=["Menu Items"]
)


@router.post(
    "",
    response_model=MenuItemResponse,
    status_code=status.HTTP_201_CREATED
)
def add_menu_items(
    data: MenuItemCreate,
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    menu = create_menu_item(data, db)

    if menu is None:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Category not found"
    )

    return menu

@router.patch(
    "/{item_id}",
    response_model=MenuItemResponse,
    
)
def update_menu_item(
    item_id:int,
    data: MenuItemUpdate,
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    menu = update_menu_item_service(item_id,data, db)

    if menu is None:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Menu Item or Category not found"
    )

    return menu


@router.delete(
    "/{item_id}"
    )
def delete_menu_item(
    item_id:int,
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    menu = delete_menu_item_service(item_id, db)

    if menu is None:
        raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Menu Item or Category not found"
    )

    return {"message": "Menu item deleted successfully"}

public_router = APIRouter(
    prefix="/menu-items",
    tags=["Menu Items"]
)

@public_router.get("", response_model=list[MenuItemResponse])

def list_menu_items(
    category_id: int | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    return get_menu_items(
        db=db,
        category_id=category_id,
        search=search,
        skip=skip,
        limit=limit
    )