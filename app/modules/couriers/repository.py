from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.couriers.models import Courier


class CourierRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, courier_id: int) -> Courier | None:
        return self.db.get(Courier, courier_id)

    def get_all(
        self, offset: int, limit: int, sort_by: str, order: str
    ) -> tuple[list[Courier], int]:
        total = self.db.scalar(select(func.count()).select_from(Courier)) or 0

        column = getattr(Courier, sort_by)
        column = column.desc() if order == "desc" else column.asc()

        query = select(Courier).order_by(column).offset(offset).limit(limit)
        return list(self.db.scalars(query).all()), total

    def create(self, data: dict) -> Courier:
        courier = Courier(**data)
        self.db.add(courier)
        self.db.commit()
        self.db.refresh(courier)
        return courier

    def update(self, courier: Courier, data: dict) -> Courier:
        for field, value in data.items():
            setattr(courier, field, value)
        self.db.commit()
        self.db.refresh(courier)
        return courier

    def delete(self, courier: Courier) -> None:
        self.db.delete(courier)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()