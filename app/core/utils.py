import logging
from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel

T = TypeVar("T")


# ---------- Logging ----------
def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


# ---------- Pagination ----------
class PaginationParams:
    """Reads ?page=1&size=10&sort_by=id&order=asc from the URL."""

    def __init__(
        self,
        page: int = Query(1, ge=1),
        size: int = Query(10, ge=1, le=100),
        sort_by: str = Query("id"),
        order: str = Query("asc", pattern="^(asc|desc)$"),
    ):
        self.page = page
        self.size = size
        self.sort_by = sort_by
        self.order = order

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


class Page(BaseModel, Generic[T]):
    """Standard response for every list endpoint."""

    items: list[T]
    total: int
    page: int
    size: int