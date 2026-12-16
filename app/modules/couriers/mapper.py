from app.core.utils import Page
from app.modules.couriers.models import Courier
from app.modules.couriers.schemas import CourierRead


def to_courier_read(courier: Courier) -> CourierRead:
    return CourierRead(
        id=courier.id,
        last_name=courier.last_name,
        first_name=courier.first_name,
        phone=courier.phone,
        vehicle=courier.vehicle,
        assigned_zone_id=courier.assigned_zone_id,
    )


def to_courier_page(
    couriers: list[Courier], total: int, page: int, size: int
) -> Page[CourierRead]:
    return Page[CourierRead](
        items=[to_courier_read(c) for c in couriers],
        total=total,
        page=page,
        size=size,
    )