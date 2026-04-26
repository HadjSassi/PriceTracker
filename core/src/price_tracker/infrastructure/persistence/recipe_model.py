from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from price_tracker.infrastructure.persistence.base import Base


class TrackingRecipeModel(Base):
    __tablename__ = "tracking_recipes"

    product_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("products.id"),
        primary_key=True,
    )
    start_url: Mapped[str] = mapped_column(Text())
    price_selector: Mapped[str] = mapped_column(Text())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    steps: Mapped[list["RecordedStepModel"]] = relationship(
        cascade="all, delete-orphan",
        order_by="RecordedStepModel.position",
    )


class RecordedStepModel(Base):
    __tablename__ = "recorded_steps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recipe_product_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("tracking_recipes.product_id"),
    )
    position: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(String(50))
    selector: Mapped[str | None] = mapped_column(Text(), nullable=True)
    value: Mapped[str | None] = mapped_column(Text(), nullable=True)
    url: Mapped[str | None] = mapped_column(Text(), nullable=True)

