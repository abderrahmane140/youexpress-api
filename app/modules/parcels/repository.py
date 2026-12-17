from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.modules.parcels.models import Parcel, StatusHistory
from app.modules.parcels.schemas import ParcelFilters

class ParcelRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, parcel_id: int) -> Parcel | None:
        return self.db.get(Parcel, parcel_id)

    def get_all(
        self,
        filters: ParcelFilters,
        offset: int,
        limit: int,
        sort_by: str,
        order: str,
    ) -> tuple[list[Parcel], int]:
        conditions = []
        if filters.status:
            conditions.append(Parcel.status == filters.status)
        if filters.zone_id:
            conditions.append(Parcel.zone_id == filters.zone_id)
        if filters.courier_id:
            conditions.append(Parcel.courier_id == filters.courier_id)
        if filters.city:
            conditions.append(Parcel.destination_city.ilike(f"%{filters.city}%"))

        total = (
            self.db.scalar(select(func.count()).select_from(Parcel).where(*conditions))
            or 0
        )

        column = getattr(Parcel, sort_by)
        column = column.desc() if order == "desc" else column.asc()

        query = (
            select(Parcel)
            .where(*conditions)
            .order_by(column)
            .offset(offset)
            .limit(limit)
        )
        return list(self.db.scalars(query).all()), total

    def create(self, data: dict, history: dict) -> Parcel:
        parcel = Parcel(**data)
        self.db.add(parcel)
        self.db.flush()  # gives the parcel its id, without saving yet
        self.db.add(StatusHistory(parcel_id=parcel.id, **history))
        self.db.commit()  # saves parcel + history together
        self.db.refresh(parcel)
        return parcel

    def update(self, parcel: Parcel, data: dict) -> Parcel:
        for field, value in data.items():
            setattr(parcel, field, value)
        self.db.commit()
        self.db.refresh(parcel)
        return parcel

    def delete(self, parcel: Parcel) -> None:
        self.db.execute(delete(StatusHistory).where(StatusHistory.parcel_id == parcel.id))
        self.db.delete(parcel)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()


    def change_status(self, parcel: Parcel, new_status: str, history: dict) -> Parcel:
        parcel.status = new_status
        self.db.add(StatusHistory(parcel_id=parcel.id, **history))
        self.db.commit()
        self.db.refresh(parcel)
        return parcel

    def get_history(self, parcel_id: int) -> list[StatusHistory]:
        query = (
            select(StatusHistory)
            .where(StatusHistory.parcel_id == parcel_id)
            .order_by(StatusHistory.timestamp, StatusHistory.id)
        )
        return list(self.db.scalars(query).all())
    