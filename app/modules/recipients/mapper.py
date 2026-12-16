from app.core.utils import Page
from app.modules.recipients.models import Recipient
from app.modules.recipients.schemas import RecipientRead


def to_recipient_read(recipient: Recipient) -> RecipientRead:
    return RecipientRead(
        id=recipient.id,
        last_name=recipient.last_name,
        first_name=recipient.first_name,
        email=recipient.email,
        phone=recipient.phone,
        address=recipient.address,
    )


def to_recipient_page(
    recipients: list[Recipient], total: int, page: int, size: int
) -> Page[RecipientRead]:
    return Page[RecipientRead](
        items=[to_recipient_read(r) for r in recipients],
        total=total,
        page=page,
        size=size,
    )