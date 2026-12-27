import json
from database import engine, SessionLocal, Base
from models import Restaurant, Dish
from pathlib import Path

# Create database tables
Base.metadata.create_all(bind=engine)

# Load dataset
DATA_DIR = Path(__file__).resolve().parent / "data"

with open(DATA_DIR / "restaurants.json", "r", encoding="utf-8") as f:
    restaurants = json.load(f)

with open(DATA_DIR / "dishes.json", "r", encoding="utf-8") as f:
    dishes = json.load(f)

# Insert data
db = SessionLocal()

try:
    for item in restaurants:
        db.merge(Restaurant(**item))

    for item in dishes:
        # Convert allergens list into text for SQLite
        item["allergens"] = ", ".join(item["allergens"]) if isinstance(item["allergens"], list) else item["allergens"]
        db.merge(Dish(**item))

    db.commit()

    print("Database created successfully!")
    print("Restaurants inserted:", db.query(Restaurant).count())
    print("Dishes inserted:", db.query(Dish).count())

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()