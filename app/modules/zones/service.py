import logging

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import BusinessRuleException, ConflictException, NotFoundException
from app.core.utils import PaginationParams
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate

logger = logging.getLogger(__name__)

ALLOWED_SORT_FIELDS = {"id", "name", "postal_code"}


class ZoneService:
    def __init__(self, repo: ZoneRepository):
        self.repo = repo

    def get_zone(self, zone_id: int) -> Zone:
        zone = self.repo.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException(f"Zone {zone_id} not found")
        return zone

    def list_zones(self, params: PaginationParams) -> tuple[list[Zone], int]:
        if params.sort_by not in ALLOWED_SORT_FIELDS:
            raise BusinessRuleException(
                f"Cannot sort by '{params.sort_by}'. Allowed: {sorted(ALLOWED_SORT_FIELDS)}"
            )
        return self.repo.get_all(params.offset, params.size, params.sort_by, params.order)

    def create_zone(self, data: ZoneCreate) -> Zone:
        zone = self.repo.create(data.model_dump())
        logger.info("Zone created: id=%s name=%s", zone.id, zone.name)
        return zone

    def update_zone(self, zone_id: int, data: ZoneUpdate) -> Zone:
        zone = self.get_zone(zone_id)
        zone = self.repo.update(zone, data.model_dump(exclude_unset=True))
        logger.info("Zone updated: id=%s", zone.id)
        return zone

    def delete_zone(self, zone_id: int) -> None:
        zone = self.get_zone(zone_id)
        try:
            self.repo.delete(zone)
        except IntegrityError:
            self.repo.rollback()
            raise ConflictException(
                f"Zone {zone_id} is used by couriers or parcels and cannot be deleted"
            )
        logger.info("Zone deleted: id=%s", zone_id)