from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.utils import Page, PaginationParams
from app.modules.couriers.mapper import to_courier_page, to_courier_read
from app.modules.couriers.repository import CourierRepository
from app.modules.couriers.schemas import CourierCreate, CourierRead, CourierUpdate
from app.modules.couriers.service import CourierService
from app.modules.zones.repository import ZoneRepository

router = APIRouter(prefix="/couriers", tags=["Couriers"])


def get_courier_service(db: Session = Depends(get_db)) -> CourierService:
    return CourierService(CourierRepository(db), ZoneRepository(db))


@router.post("", response_model=CourierRead, status_code=status.HTTP_201_CREATED)
def create_courier(data: CourierCreate, service: CourierService = Depends(get_courier_service)):
    return to_courier_read(service.create_courier(data))


@router.get("", response_model=Page[CourierRead])
def list_couriers(
    params: PaginationParams = Depends(),
    service: CourierService = Depends(get_courier_service),
):
    couriers, total = service.list_couriers(params)
    return to_courier_page(couriers, total, params.page, params.size)


@router.get("/{courier_id}", response_model=CourierRead)
def get_courier(courier_id: int, service: CourierService = Depends(get_courier_service)):
    return to_courier_read(service.get_courier(courier_id))


@router.patch("/{courier_id}", response_model=CourierRead)
def update_courier(
    courier_id: int, data: CourierUpdate, service: CourierService = Depends(get_courier_service)
):
    return to_courier_read(service.update_courier(courier_id, data))


@router.delete("/{courier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_courier(courier_id: int, service: CourierService = Depends(get_courier_service)):
    service.delete_courier(courier_id)