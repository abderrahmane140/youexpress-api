import logging

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import BusinessRuleException, ConflictException, NotFoundException
from app.core.utils import PaginationParams
from app.modules.couriers.models import Courier
from app.modules.couriers.repository import CourierRepository
from app.modules.couriers.schemas import CourierCreate, CourierUpdate
from app.modules.zones.repository import ZoneRepository

logger = logging.getLogger(__name__)

ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "vehicle", "assigned_zone_id"}


class CourierService:
    def __init__(self, repo: CourierRepository, zone_repo: ZoneRepository):
        self.repo = repo
        self.zone_repo = zone_repo

    def _check_zone_exists(self, zone_id: int | None) -> None:
        if zone_id is not None and self.zone_repo.get_by_id(zone_id) is None:
            raise NotFoundException(f"Zone {zone_id} not found")

    def get_courier(self, courier_id: int) -> Courier:
        courier = self.repo.get_by_id(courier_id)
        if courier is None:
            raise NotFoundException(f"Courier {courier_id} not found")
        return courier

    def list_couriers(self, params: PaginationParams) -> tuple[list[Courier], int]:
        if params.sort_by not in ALLOWED_SORT_FIELDS:
            raise BusinessRuleException(
                f"Cannot sort by '{params.sort_by}'. Allowed: {sorted(ALLOWED_SORT_FIELDS)}"
            )
        return self.repo.get_all(params.offset, params.size, params.sort_by, params.order)

    def create_courier(self, data: CourierCreate) -> Courier:
        self._check_zone_exists(data.assigned_zone_id)
        courier = self.repo.create(data.model_dump())
        logger.info("Courier created: id=%s", courier.id)
        return courier

    def update_courier(self, courier_id: int, data: CourierUpdate) -> Courier:
        courier = self.get_courier(courier_id)
        changes = data.model_dump(exclude_unset=True)
        self._check_zone_exists(changes.get("assigned_zone_id"))
        courier = self.repo.update(courier, changes)
        logger.info("Courier updated: id=%s", courier.id)
        return courier

    def delete_courier(self, courier_id: int) -> None:
        courier = self.get_courier(courier_id)
        try:
            self.repo.delete(courier)
        except IntegrityError:
            self.repo.rollback()
            raise ConflictException(
                f"Courier {courier_id} has parcels or history and cannot be deleted"
            )
        logger.info("Courier deleted: id=%s", courier_id)