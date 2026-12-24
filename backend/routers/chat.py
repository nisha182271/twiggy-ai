
from fastapi import APIRouter
from pydantic import BaseModel, Field

from agent.genie import chat_with_twiggy
from backend.database import SessionLocal
from backend.models.food import Food
from backend.models.restaurant import Restaurant

router = APIRouter(prefix="/chat", tags=["Twiggy AI Chat"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    session_id: str | None = Field(default=None, min_length=1, max_length=100)


@router.post("/")
def chat(request: ChatRequest):
    return chat_with_twiggy(
        request.message,
        session_id=request.session_id
    )


@router.get("/diagnostics")
def diagnostics():
    db = SessionLocal()
    try:
        return {
            "foods": db.query(Food).count(),
            "restaurants": db.query(Restaurant).count(),
            "bengaluru_restaurants": db.query(Restaurant)
                .filter(Restaurant.city.ilike("Bengaluru")).count(),
            "bengaluru_vegetarian_dishes": db.query(Food, Restaurant)
                .join(Restaurant)
                .filter(
                    Restaurant.city.ilike("Bengaluru"),
                    Restaurant.is_open.is_(True),
                    Food.veg_type == "veg"
                ).count()
        }
    finally:
        db.close()
