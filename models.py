from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=False)
    cuisine = Column(String)
    description = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    rating = Column(Float)
    open_hours = Column(String)
    is_open = Column(Boolean, default=True)
    price_band = Column(Integer)


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String, primary_key=True, index=True)
    restaurant_id = Column(String, ForeignKey("restaurants.id"))
    name = Column(String, nullable=False)
    veg_type = Column(String)
    jain_friendly = Column(Boolean, default=False)
    spice_level = Column(Integer)
    allergens = Column(String)
    price = Column(Float)
    prep_minutes = Column(Integer)
    rating = Column(Float)

class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(String, default="demo-user")
    dish_id = Column(String, ForeignKey("dishes.id"))
    quantity = Column(Integer, default=1)

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(String, default="demo-user")
    total_amount = Column(Float)
    status = Column(String, default="PLACED")
    confirmation_id = Column(String, unique=True)

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    diet = Column(String, default="veg")
    allergens = Column(String, default="")
    city = Column(String, default="Bengaluru")
    budget = Column(Float, default=500)