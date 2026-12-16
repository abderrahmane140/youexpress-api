from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.utils import Page, PaginationParams
from app.modules.senders.mapper import to_sender_page, to_sender_read
from app.modules.senders.repository import SenderRepository
from app.modules.senders.schemas import SenderCreate, SenderRead, SenderUpdate
from app.modules.senders.service import SenderService

router = APIRouter(prefix="/senders", tags=["Senders"])


def get_sender_service(db: Session = Depends(get_db)) -> SenderService:
    return SenderService(SenderRepository(db))


@router.post("", response_model=SenderRead, status_code=status.HTTP_201_CREATED)
def create_sender(data: SenderCreate, service: SenderService = Depends(get_sender_service)):
    return to_sender_read(service.create_sender(data))


@router.get("", response_model=Page[SenderRead])
def list_senders(
    params: PaginationParams = Depends(),
    service: SenderService = Depends(get_sender_service),
):
    senders, total = service.list_senders(params)
    return to_sender_page(senders, total, params.page, params.size)


@router.get("/{sender_id}", response_model=SenderRead)
def get_sender(sender_id: int, service: SenderService = Depends(get_sender_service)):
    return to_sender_read(service.get_sender(sender_id))


@router.patch("/{sender_id}", response_model=SenderRead)
def update_sender(
    sender_id: int, data: SenderUpdate, service: SenderService = Depends(get_sender_service)
):
    return to_sender_read(service.update_sender(sender_id, data))


@router.delete("/{sender_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sender(sender_id: int, service: SenderService = Depends(get_sender_service)):
    service.delete_sender(sender_id)