import logging

from sqlalchemy.exc import IntegrityError

from app.core.exceptions import BusinessRuleException, ConflictException, NotFoundException
from app.core.utils import PaginationParams
from app.modules.senders.models import Sender
from app.modules.senders.repository import SenderRepository
from app.modules.senders.schemas import SenderCreate, SenderUpdate

logger = logging.getLogger(__name__)

ALLOWED_SORT_FIELDS = {"id", "last_name", "first_name", "email"}


class SenderService:
    def __init__(self, repo: SenderRepository):
        self.repo = repo

    def get_sender(self, sender_id: int) -> Sender:
        sender = self.repo.get_by_id(sender_id)
        if sender is None:
            raise NotFoundException(f"Sender {sender_id} not found")
        return sender

    def list_senders(self, params: PaginationParams) -> tuple[list[Sender], int]:
        if params.sort_by not in ALLOWED_SORT_FIELDS:
            raise BusinessRuleException(
                f"Cannot sort by '{params.sort_by}'. Allowed: {sorted(ALLOWED_SORT_FIELDS)}"
            )
        return self.repo.get_all(params.offset, params.size, params.sort_by, params.order)

    def create_sender(self, data: SenderCreate) -> Sender:
        if self.repo.get_by_email(data.email):
            raise ConflictException(f"A sender with email {data.email} already exists")
        sender = self.repo.create(data.model_dump())
        logger.info("Sender created: id=%s email=%s", sender.id, sender.email)
        return sender

    def update_sender(self, sender_id: int, data: SenderUpdate) -> Sender:
        sender = self.get_sender(sender_id)
        changes = data.model_dump(exclude_unset=True)

        new_email = changes.get("email")
        if new_email and new_email != sender.email and self.repo.get_by_email(new_email):
            raise ConflictException(f"A sender with email {new_email} already exists")

        sender = self.repo.update(sender, changes)
        logger.info("Sender updated: id=%s", sender.id)
        return sender

    def delete_sender(self, sender_id: int) -> None:
        sender = self.get_sender(sender_id)
        try:
            self.repo.delete(sender)
        except IntegrityError:
            self.repo.rollback()
            raise ConflictException(
                f"Sender {sender_id} has parcels and cannot be deleted"
            )
        logger.info("Sender deleted: id=%s", sender_id)