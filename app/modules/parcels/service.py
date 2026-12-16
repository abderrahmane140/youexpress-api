import logging

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import BusinessRuleException, ConflictException, NotFoundException
from app.core.utils import PaginationParams
from app.modules.couriers.repository import CourierRepository
from app.modules.parcels.models import Parcel, ParcelStatus
from app.modules.parcels.repository import ParcelRepository
from app.modules.parcels.schemas import ParcelAssign, ParcelCreate, ParcelFilters, ParcelUpdate
from app.modules.recipients.repository import RecipientRepository
from app.modules.senders.repository import SenderRepository
from app.modules.zones.repository import ZoneRepository

logger = logging.getLogger(__name__)

ALLOWED_SORT_FIELDS = {"id", "weight", "status", "destination_city", "zone_id", "courier_id"}


class ParcelService:
    def __init__(
        self,
        repo: ParcelRepository,
        sender_repo: SenderRepository,
        recipient_repo: RecipientRepository,
        zone_repo: ZoneRepository,
        courier_repo: CourierRepository,
    ):
        self.repo = repo
        self.sender_repo = sender_repo
        self.recipient_repo = recipient_repo
        self.zone_repo = zone_repo
        self.courier_repo = courier_repo

    # ---------- helpers ----------
    def _check_recipient(self, recipient_id: int) -> None:
        if self.recipient_repo.get_by_id(recipient_id) is None:
            raise NotFoundException(f"Recipient {recipient_id} not found")

    def _check_zone(self, zone_id: int) -> None:
        if self.zone_repo.get_by_id(zone_id) is None:
            raise NotFoundException(f"Zone {zone_id} not found")

    def _check_not_delivered(self, parcel: Parcel) -> None:
        if parcel.status == ParcelStatus.DELIVERED.value:
            raise BusinessRuleException("A delivered parcel cannot be modified")

    # ---------- use cases ----------
    def get_parcel(self, parcel_id: int) -> Parcel:
        parcel = self.repo.get_by_id(parcel_id)
        if parcel is None:
            raise NotFoundException(f"Parcel {parcel_id} not found")
        return parcel

    def list_parcels(
        self, filters: ParcelFilters, params: PaginationParams
    ) -> tuple[list[Parcel], int]:
        if params.sort_by not in ALLOWED_SORT_FIELDS:
            raise BusinessRuleException(
                f"Cannot sort by '{params.sort_by}'. Allowed: {sorted(ALLOWED_SORT_FIELDS)}"
            )
        return self.repo.get_all(
            filters, params.offset, params.size, params.sort_by, params.order
        )

    def create_parcel(self, data: ParcelCreate) -> Parcel:
        if self.sender_repo.get_by_id(data.sender_id) is None:
            raise NotFoundException(f"Sender {data.sender_id} not found")
        self._check_recipient(data.recipient_id)
        self._check_zone(data.zone_id)

        parcel = self.repo.create(data.model_dump())
        logger.info("Parcel created: id=%s zone=%s", parcel.id, parcel.zone_id)
        return parcel

    def update_parcel(self, parcel_id: int, data: ParcelUpdate) -> Parcel:
        parcel = self.get_parcel(parcel_id)
        self._check_not_delivered(parcel)

        changes = data.model_dump(exclude_unset=True)
        if "recipient_id" in changes and changes["recipient_id"] is not None:
            self._check_recipient(changes["recipient_id"])
        if "zone_id" in changes and changes["zone_id"] is not None:
            self._check_zone(changes["zone_id"])

        parcel = self.repo.update(parcel, changes)
        logger.info("Parcel updated: id=%s", parcel.id)
        return parcel

    def assign_courier(self, parcel_id: int, data: ParcelAssign) -> Parcel:
        parcel = self.get_parcel(parcel_id)
        self._check_not_delivered(parcel)

        courier = self.courier_repo.get_by_id(data.courier_id)
        if courier is None:
            raise NotFoundException(f"Courier {data.courier_id} not found")

        if courier.assigned_zone_id is not None and courier.assigned_zone_id != parcel.zone_id:
            raise BusinessRuleException(
                f"Courier {courier.id} works in zone {courier.assigned_zone_id}, "
                f"but the parcel is in zone {parcel.zone_id}"
            )

        parcel = self.repo.update(parcel, {"courier_id": courier.id})
        logger.info("Parcel %s assigned to courier %s", parcel.id, courier.id)
        return parcel

    def delete_parcel(self, parcel_id: int) -> None:
        parcel = self.get_parcel(parcel_id)
        try:
            self.repo.delete(parcel)
        except IntegrityError:
            self.repo.rollback()
            raise ConflictException(f"Parcel {parcel_id} cannot be deleted")
        logger.info("Parcel deleted: id=%s", parcel_id)