from fastapi import Query
from pydantic import BaseModel, Field
from datetime import datetime

from app.modules.parcels.models import ParcelStatus


class ParcelCreate(BaseModel):
    description: str = Field(min_length=1, max_length=255)
    weight: float = Field(gt=0)
    destination_city: str = Field(min_length=1, max_length=100)
    sender_id: int
    recipient_id: int
    zone_id: int


class ParcelUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=1, max_length=255)
    weight: float | None = Field(default=None, gt=0)
    destination_city: str | None = Field(default=None, min_length=1, max_length=100)
    recipient_id: int | None = None
    zone_id: int | None = None


class ParcelAssign(BaseModel):
    courier_id: int


class ParcelRead(BaseModel):
    id: int
    description: str
    weight: float
    status: str
    destination_city: str
    courier_id: int | None
    sender_id: int
    recipient_id: int
    zone_id: int


class ParcelFilters:
    """Reads ?status=...&zone_id=...&city=...&courier_id=... from the URL."""

    def __init__(
        self,
        status: ParcelStatus | None = Query(None),
        zone_id: int | None = Query(None),
        city: str | None = Query(None),
        courier_id: int | None = Query(None),
    ):
        self.status = status.value if status else None
        self.zone_id = zone_id
        self.city = city
        self.courier_id = courier_id

class ParcelStatusUpdate(BaseModel):
    status: ParcelStatus


class StatusHistoryRead(BaseModel):
    id: int
    parcel_id: int
    old_status: str | None
    new_status: str
    timestamp: datetime
    courier_id: int | None