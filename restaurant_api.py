from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Restaurant

router = APIRouter()


@router.get("/restaurants")
def search_restaurants(city: str, db: Session = Depends(get_db)):
    restaurants = db.query(Restaurant).filter(
        Restaurant.city.ilike(f"%{city}%")
    ).all()

    return restaurants

from models import Dish


@router.get("/restaurants/{restaurant_id}/menu")
def get_menu(restaurant_id: str, db: Session = Depends(get_db)):
    dishes = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    ).all()

    return dishes