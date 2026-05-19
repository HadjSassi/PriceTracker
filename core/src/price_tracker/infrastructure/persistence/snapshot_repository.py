from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from price_tracker.application.dto import SnapshotDraft
from price_tracker.domain.entities.price_snapshot import PriceSnapshot
from price_tracker.infrastructure.persistence.snapshot_model import PriceSnapshotModel


class SnapshotRepository:
    def __init__(
        self,
        session_factory: sessionmaker,
        history_csv_path: Path | None = None,
    ) -> None:
        self._session_factory = session_factory
        self._history_csv_path = history_csv_path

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
        self._append_to_history(
            snapshot,
            product_title=draft.product_title,
            product_url=draft.product_url,
        )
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

    def _append_to_history(
        self,
        snapshot: PriceSnapshotModel,
        product_title: str | None = None,
        product_url: str | None = None,
    ) -> None:
        csv_path = self._resolve_history_csv_path()
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        write_header = not csv_path.exists()
        with csv_path.open("a", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            if write_header:
                writer.writerow(
                    [
                        "snapshot_id",
                        "product_id",
                        "product_title",
                        "product_url",
                        "recorded_at",
                        "amount",
                        "currency",
                        "raw_value",
                    ]
                )
            writer.writerow(
                [
                    snapshot.id,
                    snapshot.product_id,
                    product_title or "",
                    product_url or "",
                    snapshot.recorded_at.isoformat(),
                    f"{snapshot.amount}",
                    snapshot.currency,
                    snapshot.raw_value,
                ]
            )

    def _resolve_history_csv_path(self) -> Path:
        if self._history_csv_path is not None:
            return self._history_csv_path
        bind = self._session_factory.kw["bind"]
        database_path = getattr(bind.url, "database", None)
        if database_path:
            return Path(database_path).parent / "tracking_history.csv"
        return Path("core/data/tracking_history.csv")


