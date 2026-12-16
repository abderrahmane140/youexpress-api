from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import register_exception_handlers
from app.core.utils import setup_logging
from app.modules.zones.router import router as zones_router
from app.modules.senders.router import router as senders_router
from app.modules.recipients.router import router as recipients_router
from app.modules.couriers.router import router as couriers_router
from app.modules.parcels.router import router as parcels_router

setup_logging()

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

register_exception_handlers(app)

app.include_router(zones_router)

app.include_router(senders_router)
app.include_router(recipients_router)
app.include_router(couriers_router)

app.include_router(parcels_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "connected"}