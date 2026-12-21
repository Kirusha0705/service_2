from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, Date
from sqlalchemy.orm import Mapped, mapped_column

from src.base_model import Base


class MaintenanceModel(Base):
    __tablename__ = 'maintenance'

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )
    last_date_maintenance: Mapped[date] = mapped_column(Date, nullable=False)
    next_date_maintenance: Mapped[date] = mapped_column(Date, nullable=False)
    idempotency_key: Mapped[UUID] = mapped_column(nullable=False, unique=True)

    __table_args__ = (
        CheckConstraint(
            'next_date_maintenance > last_date_maintenance'
        ),
    )
