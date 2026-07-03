from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.reviews import Review as ReviewModel
from app.db_depends import get_async_db
from app.auth import get_current_buyer, get_current_user, get_current_admin
from app.models.users import User as UserModel
from app.models.products import Product as ProductModel
from sqlalchemy.sql import func
from app.schemas import ReviewCreate, Review

router = APIRouter(
    prefix="/reviews",
    tags=["reviews"],
)

async def update_product_rating(db: AsyncSession, product_id: int):
    result = await db.execute(
        select(func.avg(ReviewModel.grade)).where(
            ReviewModel.product_id == product_id,
            ReviewModel.is_active == True
        )
    )
    avg_rating = result.scalar() or 0.0
    product = await db.get(ProductModel, product_id)
    product.rating = avg_rating


@router.get("/")
async def get_all_reviews(db: AsyncSession = Depends(get_async_db)):
    """
    Получение всех отзывов
    """
    reviews = await db.scalars(select(ReviewModel).where(ReviewModel.is_active == True))
    return reviews.all()

@router.post("/", response_model=Review, status_code=status.HTTP_201_CREATED)
async def create_new_review(
        review: ReviewCreate,
        db: AsyncSession = Depends(get_async_db),
        current_user: UserModel = Depends(get_current_buyer)):
    product = await db.scalar(select(ProductModel).where(ProductModel.id == review.product_id,
                                                         ProductModel.is_active == True))
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    review_model = ReviewModel(**review.model_dump(), user_id=current_user.id)
    db.add(review_model)
    await db.flush()
    await update_product_rating(db, review_model.product_id)
    await db.commit()
    await db.refresh(review_model)
    return review_model


@router.delete("/{review_id}")
async def delete_review_by_id(review_id: int,
                              db: AsyncSession = Depends(get_async_db),
                              current_user: UserModel = Depends(get_current_user)):
    review = await db.scalar(select(ReviewModel).where(ReviewModel.id == review_id,
                                                        ReviewModel.is_active == True))
    if review is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found or inactive")
    if review.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    review.is_active = False
    await db.flush()
    await update_product_rating(db, review.product_id)
    await db.commit()
    return {"message": "Review deleted"}

