from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.senders.models import Sender


class SenderRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, sender_id: int) -> Sender | None:
        return self.db.get(Sender, sender_id)

    def get_by_email(self, email: str) -> Sender | None:
        return self.db.scalar(select(Sender).where(Sender.email == email))

    def get_all(
        self, offset: int, limit: int, sort_by: str, order: str
    ) -> tuple[list[Sender], int]:
        total = self.db.scalar(select(func.count()).select_from(Sender)) or 0

        column = getattr(Sender, sort_by)
        column = column.desc() if order == "desc" else column.asc()

        query = select(Sender).order_by(column).offset(offset).limit(limit)
        return list(self.db.scalars(query).all()), total

    def create(self, data: dict) -> Sender:
        sender = Sender(**data)
        self.db.add(sender)
        self.db.commit()
        self.db.refresh(sender)
        return sender

    def update(self, sender: Sender, data: dict) -> Sender:
        for field, value in data.items():
            setattr(sender, field, value)
        self.db.commit()
        self.db.refresh(sender)
        return sender

    def delete(self, sender: Sender) -> None:
        self.db.delete(sender)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()