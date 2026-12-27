from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import Order, CartItem, Dish, Restaurant
import uuid

router = APIRouter()


@router.post("/orders/preview")
def preview_order(db: Session = Depends(get_db)):

    cart_items = db.query(CartItem).filter(
        CartItem.user_id == "demo-user"
    ).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total = 0

    for item in cart_items:
        dish = db.query(Dish).filter(Dish.id == item.dish_id).first()

        if not dish:
            raise HTTPException(status_code=404, detail="Dish not found")

        restaurant = db.query(Restaurant).filter(
            Restaurant.id == dish.restaurant_id
        ).first()

        if not restaurant or not restaurant.is_open:
            raise HTTPException(
                status_code=400,
                detail="Restaurant is closed"
            )

        total += dish.price * item.quantity

    confirmation_id = str(uuid.uuid4())

    order = Order(
        user_id="demo-user",
        total_amount=total,
        status="PREVIEW",
        confirmation_id=confirmation_id
    )

    db.add(order)
    db.commit()

    return {
        "message": "Please confirm your order",
        "confirmation_id": confirmation_id,
        "total_amount": total
    }


class ConfirmOrderRequest(BaseModel):
    confirmation_id: str


@router.post("/orders/place")
def place_order(
    request: ConfirmOrderRequest,
    db: Session = Depends(get_db)
):

    order = db.query(Order).filter(
        Order.confirmation_id == request.confirmation_id,
        Order.user_id == "demo-user",
        Order.status == "PREVIEW"
    ).first()

    if not order:
        raise HTTPException(
            status_code=400,
            detail="Invalid confirmation ID"
        )

    order.status = "PLACED"

    db.query(CartItem).filter(
        CartItem.user_id == "demo-user"
    ).delete()

    db.commit()

    return {
        "message": "Order placed successfully",
        "order_id": order.id,
        "status": order.status,
        "total_amount": order.total_amount
    }

@router.get("/orders/{order_id}")
def track_order(order_id: int, db: Session = Depends(get_db)):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == "demo-user"
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return {
        "order_id": order.id,
        "status": order.status,
        "total_amount": order.total_amount
    }


@router.post("/orders/{order_id}/cancel")
def cancel_order(order_id: int, db: Session = Depends(get_db)):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == "demo-user"
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.status in ["DELIVERED", "CANCELLED"]:
        raise HTTPException(status_code=400, detail="Order cannot be cancelled")

    order.status = "CANCELLED"
    db.commit()

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status
    }