from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ParcelStatus(str, Enum):
    CREATED = "created"
    COLLECTED = "collected"
    IN_STOCK = "in stock"
    IN_TRANSIT = "in transit"
    DELIVERED = "delivered"


class Parcel(Base):
    __tablename__ = "parcels"

    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(String(255))
    weight: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(20), default=ParcelStatus.CREATED.value)
    destination_city: Mapped[str] = mapped_column(String(100))
    courier_id: Mapped[int | None] = mapped_column(ForeignKey("couriers.id"))
    sender_id: Mapped[int] = mapped_column(ForeignKey("senders.id"))
    recipient_id: Mapped[int] = mapped_column(ForeignKey("recipients.id"))
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id"))


class StatusHistory(Base):
    __tablename__ = "status_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    parcel_id: Mapped[int] = mapped_column(ForeignKey("parcels.id"))
    old_status: Mapped[str | None] = mapped_column(String(20))
    new_status: Mapped[str] = mapped_column(String(20))
    timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    courier_id: Mapped[int | None] = mapped_column(ForeignKey("couriers.id"))