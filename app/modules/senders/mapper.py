from app.core.utils import Page
from app.modules.senders.models import Sender
from app.modules.senders.schemas import SenderRead


def to_sender_read(sender: Sender) -> SenderRead:
    return SenderRead(
        id=sender.id,
        last_name=sender.last_name,
        first_name=sender.first_name,
        email=sender.email,
        phone=sender.phone,
        address=sender.address,
    )


def to_sender_page(senders: list[Sender], total: int, page: int, size: int) -> Page[SenderRead]:
    return Page[SenderRead](
        items=[to_sender_read(s) for s in senders],
        total=total,
        page=page,
        size=size,
    )