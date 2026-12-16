from app.core.utils import Page
from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneRead


def to_zone_read(zone: Zone) -> ZoneRead:
    return ZoneRead(id=zone.id, name=zone.name, postal_code=zone.postal_code)


def to_zone_page(zones: list[Zone], total: int, page: int, size: int) -> Page[ZoneRead]:
    return Page[ZoneRead](
        items=[to_zone_read(z) for z in zones],
        total=total,
        page=page,
        size=size,
    )