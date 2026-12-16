from pydantic import BaseModel, Field


class ZoneCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    postal_code: str = Field(min_length=1, max_length=10)


class ZoneUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    postal_code: str | None = Field(default=None, min_length=1, max_length=10)


class ZoneRead(BaseModel):
    id: int
    name: str
    postal_code: str