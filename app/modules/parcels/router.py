from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.utils import Page, PaginationParams
from app.modules.couriers.repository import CourierRepository
from app.modules.parcels.mapper import to_history_read, to_parcel_page, to_parcel_read
from app.modules.parcels.repository import ParcelRepository
from app.modules.parcels.schemas import (
    ParcelAssign,
    ParcelCreate,
    ParcelFilters,
    ParcelRead,
    ParcelStatusUpdate,
    ParcelUpdate,
    StatusHistoryRead,
)
from app.modules.parcels.service import ParcelService
from app.modules.recipients.repository import RecipientRepository
from app.modules.senders.repository import SenderRepository
from app.modules.zones.repository import ZoneRepository

router = APIRouter(prefix="/parcels", tags=["Parcels"])


def get_parcel_service(db: Session = Depends(get_db)) -> ParcelService:
    return ParcelService(
        ParcelRepository(db),
        SenderRepository(db),
        RecipientRepository(db),
        ZoneRepository(db),
        CourierRepository(db),
    )


@router.post("", response_model=ParcelRead, status_code=status.HTTP_201_CREATED)
def create_parcel(data: ParcelCreate, service: ParcelService = Depends(get_parcel_service)):
    return to_parcel_read(service.create_parcel(data))


@router.get("", response_model=Page[ParcelRead])
def list_parcels(
    filters: ParcelFilters = Depends(),
    params: PaginationParams = Depends(),
    service: ParcelService = Depends(get_parcel_service),
):
    parcels, total = service.list_parcels(filters, params)
    return to_parcel_page(parcels, total, params.page, params.size)


@router.get("/{parcel_id}", response_model=ParcelRead)
def get_parcel(parcel_id: int, service: ParcelService = Depends(get_parcel_service)):
    return to_parcel_read(service.get_parcel(parcel_id))


@router.patch("/{parcel_id}", response_model=ParcelRead)
def update_parcel(
    parcel_id: int, data: ParcelUpdate, service: ParcelService = Depends(get_parcel_service)
):
    return to_parcel_read(service.update_parcel(parcel_id, data))


@router.patch("/{parcel_id}/assign", response_model=ParcelRead)
def assign_courier(
    parcel_id: int, data: ParcelAssign, service: ParcelService = Depends(get_parcel_service)
):
    return to_parcel_read(service.assign_courier(parcel_id, data))


@router.patch("/{parcel_id}/status", response_model=ParcelRead)
def change_status(
    parcel_id: int,
    data: ParcelStatusUpdate,
    service: ParcelService = Depends(get_parcel_service),
):
    return to_parcel_read(service.change_status(parcel_id, data))


@router.get("/{parcel_id}/history", response_model=list[StatusHistoryRead])
def get_history(parcel_id: int, service: ParcelService = Depends(get_parcel_service)):
    return [to_history_read(h) for h in service.get_history(parcel_id)]

@router.delete("/{parcel_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_parcel(parcel_id: int, service: ParcelService = Depends(get_parcel_service)):
    service.delete_parcel(parcel_id)