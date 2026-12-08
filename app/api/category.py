from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.menu import CategoryCreate, CategoryResponse
from app.services.category_service import create_category
from app.core.dependencies import require_role

router = APIRouter(
    prefix="/admin/categories",
    tags=["Categories"]
)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED
)
def add_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    category = create_category(data, db)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists"
        )

    return category