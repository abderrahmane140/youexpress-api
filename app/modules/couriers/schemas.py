from pydantic import BaseModel, Field


class CourierCreate(BaseModel):
    last_name: str = Field(min_length=1, max_length=100)
    first_name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=1, max_length=20)
    vehicle: str = Field(min_length=1, max_length=100)
    assigned_zone_id: int | None = None


class CourierUpdate(BaseModel):
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    phone: str | None = Field(default=None, min_length=1, max_length=20)
    vehicle: str | None = Field(default=None, min_length=1, max_length=100)
    assigned_zone_id: int | None = None


class CourierRead(BaseModel):
    id: int
    last_name: str
    first_name: str
    phone: str
    vehicle: str
    assigned_zone_id: int | None