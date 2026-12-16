import logging

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import BusinessRuleException, ConflictException, NotFoundException
from app.core.utils import PaginationParams
from app.modules.recipients.models import Recipient
from app.modules.recipients.repository import RecipientRepository
from app.modules.recipients.schemas import RecipientCreate, RecipientUpdate

logger = logging.getLogger(__name__)

ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "email"}


class RecipientService:
    def __init__(self, repo: RecipientRepository):
        self.repo = repo

    def get_recipient(self, recipient_id: int) -> Recipient:
        recipient = self.repo.get_by_id(recipient_id)
        if recipient is None:
            raise NotFoundException(f"Recipient {recipient_id} not found")
        return recipient

    def list_recipients(self, params: PaginationParams) -> tuple[list[Recipient], int]:
        if params.sort_by not in ALLOWED_SORT_FIELDS:
            raise BusinessRuleException(
                f"Cannot sort by '{params.sort_by}'. Allowed: {sorted(ALLOWED_SORT_FIELDS)}"
            )
        return self.repo.get_all(params.offset, params.size, params.sort_by, params.order)

    def create_recipient(self, data: RecipientCreate) -> Recipient:
        recipient = self.repo.create(data.model_dump())
        logger.info("Recipient created: id=%s", recipient.id)
        return recipient

    def update_recipient(self, recipient_id: int, data: RecipientUpdate) -> Recipient:
        recipient = self.get_recipient(recipient_id)
        recipient = self.repo.update(recipient, data.model_dump(exclude_unset=True))
        logger.info("Recipient updated: id=%s", recipient.id)
        return recipient

    def delete_recipient(self, recipient_id: int) -> None:
        recipient = self.get_recipient(recipient_id)
        try:
            self.repo.delete(recipient)
        except IntegrityError:
            self.repo.rollback()
            raise ConflictException(
                f"Recipient {recipient_id} has parcels and cannot be deleted"
            )
        logger.info("Recipient deleted: id=%s", recipient_id)