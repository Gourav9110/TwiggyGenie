from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import CartItem, Dish
from pydantic import BaseModel

router = APIRouter()


class AddToCartRequest(BaseModel):
    dish_id: str
    quantity: int = 1


@router.post("/cart/add")
def add_to_cart(request: AddToCartRequest, db: Session = Depends(get_db)):

    if request.quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be at least 1")

    dish = db.query(Dish).filter(Dish.id == request.dish_id).first()

    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")

    cart_item = db.query(CartItem).filter(
        CartItem.dish_id == request.dish_id,
        CartItem.user_id == "demo-user"
    ).first()

    if cart_item:
        cart_item.quantity += request.quantity
    else:
        cart_item = CartItem(
            user_id="demo-user",
            dish_id=request.dish_id,
            quantity=request.quantity
        )
        db.add(cart_item)

    db.commit()

    return {"message": "Food added to cart successfully"}


@router.get("/cart")
def view_cart(db: Session = Depends(get_db)):

    items = db.query(CartItem).filter(
        CartItem.user_id == "demo-user"
    ).all()

    result = []
    total = 0

    for item in items:
        dish = db.query(Dish).filter(Dish.id == item.dish_id).first()

        if dish:
            subtotal = dish.price * item.quantity
            total += subtotal

            result.append({
                "dish_id": dish.id,
                "name": dish.name,
                "price": dish.price,
                "quantity": item.quantity,
                "subtotal": subtotal
            })

    return {
        "items": result,
        "total": total
    }