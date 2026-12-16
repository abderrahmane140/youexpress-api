from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.utils import Page, PaginationParams
from app.modules.recipients.mapper import to_recipient_page, to_recipient_read
from app.modules.recipients.repository import RecipientRepository
from app.modules.recipients.schemas import RecipientCreate, RecipientRead, RecipientUpdate
from app.modules.recipients.service import RecipientService

router = APIRouter(prefix="/recipients", tags=["Recipients"])


def get_recipient_service(db: Session = Depends(get_db)) -> RecipientService:
    return RecipientService(RecipientRepository(db))


@router.post("", response_model=RecipientRead, status_code=status.HTTP_201_CREATED)
def create_recipient(
    data: RecipientCreate, service: RecipientService = Depends(get_recipient_service)
):
    return to_recipient_read(service.create_recipient(data))


@router.get("", response_model=Page[RecipientRead])
def list_recipients(
    params: PaginationParams = Depends(),
    service: RecipientService = Depends(get_recipient_service),
):
    recipients, total = service.list_recipients(params)
    return to_recipient_page(recipients, total, params.page, params.size)


@router.get("/{recipient_id}", response_model=RecipientRead)
def get_recipient(
    recipient_id: int, service: RecipientService = Depends(get_recipient_service)
):
    return to_recipient_read(service.get_recipient(recipient_id))


@router.patch("/{recipient_id}", response_model=RecipientRead)
def update_recipient(
    recipient_id: int,
    data: RecipientUpdate,
    service: RecipientService = Depends(get_recipient_service),
):
    return to_recipient_read(service.update_recipient(recipient_id, data))


@router.delete("/{recipient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipient(
    recipient_id: int, service: RecipientService = Depends(get_recipient_service)
):
    service.delete_recipient(recipient_id)