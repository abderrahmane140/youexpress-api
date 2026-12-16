from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.utils import Page, PaginationParams
from app.modules.zones.mapper import to_zone_page, to_zone_read
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate
from app.modules.zones.service import ZoneService

router = APIRouter(prefix="/zones", tags=["Zones"])


def get_zone_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(ZoneRepository(db))


@router.post("", response_model=ZoneRead, status_code=status.HTTP_201_CREATED)
def create_zone(data: ZoneCreate, service: ZoneService = Depends(get_zone_service)):
    return to_zone_read(service.create_zone(data))


@router.get("", response_model=Page[ZoneRead])
def list_zones(
    params: PaginationParams = Depends(),
    service: ZoneService = Depends(get_zone_service),
):
    zones, total = service.list_zones(params)
    return to_zone_page(zones, total, params.page, params.size)


@router.get("/{zone_id}", response_model=ZoneRead)
def get_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    return to_zone_read(service.get_zone(zone_id))


@router.patch("/{zone_id}", response_model=ZoneRead)
def update_zone(
    zone_id: int, data: ZoneUpdate, service: ZoneService = Depends(get_zone_service)
):
    return to_zone_read(service.update_zone(zone_id, data))


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    service.delete_zone(zone_id)