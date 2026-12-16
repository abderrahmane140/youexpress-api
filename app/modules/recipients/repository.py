from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.recipients.models import Recipient


class RecipientRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, recipient_id: int) -> Recipient | None:
        return self.db.get(Recipient, recipient_id)

    def get_all(
        self, offset: int, limit: int, sort_by: str, order: str
    ) -> tuple[list[Recipient], int]:
        total = self.db.scalar(select(func.count()).select_from(Recipient)) or 0

        column = getattr(Recipient, sort_by)
        column = column.desc() if order == "desc" else column.asc()

        query = select(Recipient).order_by(column).offset(offset).limit(limit)
        return list(self.db.scalars(query).all()), total

    def create(self, data: dict) -> Recipient:
        recipient = Recipient(**data)
        self.db.add(recipient)
        self.db.commit()
        self.db.refresh(recipient)
        return recipient

    def update(self, recipient: Recipient, data: dict) -> Recipient:
        for field, value in data.items():
            setattr(recipient, field, value)
        self.db.commit()
        self.db.refresh(recipient)
        return recipient

    def delete(self, recipient: Recipient) -> None:
        self.db.delete(recipient)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()