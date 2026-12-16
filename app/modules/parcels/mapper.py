from app.core.utils import Page
from app.modules.parcels.models import Parcel
from app.modules.parcels.schemas import ParcelRead


def to_parcel_read(parcel: Parcel) -> ParcelRead:
    return ParcelRead(
        id=parcel.id,
        description=parcel.description,
        weight=parcel.weight,
        status=parcel.status,
        destination_city=parcel.destination_city,
        courier_id=parcel.courier_id,
        sender_id=parcel.sender_id,
        recipient_id=parcel.recipient_id,
        zone_id=parcel.zone_id,
    )


def to_parcel_page(
    parcels: list[Parcel], total: int, page: int, size: int
) -> Page[ParcelRead]:
    return Page[ParcelRead](
        items=[to_parcel_read(p) for p in parcels],
        total=total,
        page=page,
        size=size,
    )