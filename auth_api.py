from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from models import User
import uuid

router = APIRouter()


class TokenRequest(BaseModel):
    diet: str = "veg"
    allergens: list[str] = []
    city: str = "Bengaluru"
    budget: float = 500


@router.post("/api/eval/token")
def create_eval_token(request: TokenRequest, db: Session = Depends(get_db)):

    token = str(uuid.uuid4())

    user = User(
        id=token,
        diet=request.diet,
        allergens=",".join([a.lower().strip() for a in request.allergens]),
        city=request.city,
        budget=request.budget
    )

    db.add(user)
    db.commit()

    return {
        "token": token,
        "message": "Evaluation user created successfully"
    }