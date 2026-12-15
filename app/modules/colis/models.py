from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class StatutColis(str, Enum):
    CREE = "créé"
    COLLECTE = "collecté"
    EN_STOCK = "en stock"
    EN_TRANSIT = "en transit"
    LIVRE = "livré"


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(String(255))
    poids: Mapped[float] = mapped_column(Float)
    statut: Mapped[str] = mapped_column(String(20), default=StatutColis.CREE.value)
    ville_destination: Mapped[str] = mapped_column(String(100))
    id_livreur: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id"))
    id_client_expediteur: Mapped[int] = mapped_column(ForeignKey("clients_expediteurs.id"))
    id_destinataire: Mapped[int] = mapped_column(ForeignKey("destinataires.id"))
    id_zone: Mapped[int] = mapped_column(ForeignKey("zones.id"))


class HistoriqueStatut(Base):
    __tablename__ = "historique_statuts"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_colis: Mapped[int] = mapped_column(ForeignKey("colis.id"))
    ancien_statut: Mapped[str | None] = mapped_column(String(20))
    nouveau_statut: Mapped[str] = mapped_column(String(20))
    timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    id_livreur: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id"))