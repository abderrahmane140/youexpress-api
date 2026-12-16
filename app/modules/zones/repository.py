from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.zones.models import Zone


class ZoneRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, zone_id: int) -> Zone | None:
        return self.db.get(Zone, zone_id)

    def get_all(
        self, offset: int, limit: int, sort_by: str, order: str
    ) -> tuple[list[Zone], int]:
        total = self.db.scalar(select(func.count()).select_from(Zone)) or 0

        column = getattr(Zone, sort_by)
        column = column.desc() if order == "desc" else column.asc()

        query = select(Zone).order_by(column).offset(offset).limit(limit)
        zones = list(self.db.scalars(query).all())
        return zones, total

    def create(self, data: dict) -> Zone:
        zone = Zone(**data)
        self.db.add(zone)
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def update(self, zone: Zone, data: dict) -> Zone:
        for field, value in data.items():
            setattr(zone, field, value)
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()