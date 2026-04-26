from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from price_tracker.application.dto import SnapshotDraft
from price_tracker.domain.entities.price_snapshot import PriceSnapshot
from price_tracker.infrastructure.persistence.snapshot_model import PriceSnapshotModel


class SnapshotRepository:
    def __init__(self, session_factory: sessionmaker) -> None:
        self._session_factory = session_factory

    def create_snapshot(self, draft: SnapshotDraft) -> PriceSnapshot:
        snapshot = PriceSnapshotModel(
            id=str(uuid4()),
            product_id=draft.product_id,
            amount=draft.amount,
            currency=draft.currency,
            raw_value=draft.raw_value,
            recorded_at=datetime.now(timezone.utc),
        )
        with self._session_factory() as session:
            session.add(snapshot)
            session.commit()
        return self._to_entity(snapshot)

    def list_for_product(self, product_id: str) -> list[PriceSnapshot]:
        statement = (
            select(PriceSnapshotModel)
            .where(PriceSnapshotModel.product_id == product_id)
            .order_by(PriceSnapshotModel.recorded_at.asc())
        )
        with self._session_factory() as session:
            return [self._to_entity(item) for item in session.scalars(statement)]

    @staticmethod
    def _to_entity(model: PriceSnapshotModel) -> PriceSnapshot:
        return PriceSnapshot(
            id=model.id,
            product_id=model.product_id,
            amount=model.amount,
            currency=model.currency,
            raw_value=model.raw_value,
            recorded_at=model.recorded_at,
        )


