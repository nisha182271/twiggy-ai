from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    JSON,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


class CustomerPreference(Base):
    __tablename__ = "customer_preferences"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    session_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )

    preferred_city: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    veg_type: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    jain_friendly: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True,
    )

    max_spice_level: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    max_price: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    exclude_allergens: Mapped[list] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )