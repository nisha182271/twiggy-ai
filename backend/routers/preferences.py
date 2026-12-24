
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError

from backend.database import SessionLocal
from backend.models.customer_preferences import CustomerPreference

router = APIRouter(prefix="/preferences", tags=["Customer Preferences"])


class PreferenceRequest(BaseModel):
    preferred_city: str | None = Field(default=None, max_length=50)
    veg_type: str | None = Field(default=None, max_length=20)
    jain_friendly: bool | None = None
    max_spice_level: int | None = Field(default=None, ge=0, le=5)
    max_price: float | None = Field(default=None, ge=0)
    exclude_allergens: list[str] = Field(default_factory=list, max_length=30)


@router.get("/{session_id}")
def get_preferences(session_id: str):
    db = SessionLocal()
    try:
        preference = db.query(CustomerPreference).filter(
            CustomerPreference.session_id == session_id
        ).first()

        if not preference:
            return {"session_id": session_id, "preferences": None}

        return {
            "session_id": preference.session_id,
            "preferences": {
                "preferred_city": preference.preferred_city,
                "veg_type": preference.veg_type,
                "jain_friendly": preference.jain_friendly,
                "max_spice_level": preference.max_spice_level,
                "max_price": preference.max_price,
                "exclude_allergens": preference.exclude_allergens,
            },
        }
    finally:
        db.close()


@router.put("/{session_id}")
def save_preferences(session_id: str, request: PreferenceRequest):
    db = SessionLocal()
    try:
        preference = db.query(CustomerPreference).filter(
            CustomerPreference.session_id == session_id
        ).first()

        if not preference:
            preference = CustomerPreference(session_id=session_id)
            db.add(preference)

        preference.preferred_city = request.preferred_city
        preference.veg_type = request.veg_type
        preference.jain_friendly = request.jain_friendly
        preference.max_spice_level = request.max_spice_level
        preference.max_price = request.max_price
        preference.exclude_allergens = request.exclude_allergens

        db.commit()
        db.refresh(preference)

        return {
            "message": "Preferences saved successfully",
            "session_id": preference.session_id,
        }
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save preferences",
        )
    finally:
        db.close()
