from datetime import date
from uuid import UUID

from pydantic import BaseModel, model_validator, ConfigDict


class MaintenanceCreate(BaseModel):
    idempotency_key: UUID
    last_date_maintenance: date
    next_date_maintenance: date

    @model_validator(mode='after')
    def check_date(self):
        if self.last_date_maintenance >= self.next_date_maintenance:
            raise ValueError('Date of last maintenance cannot be greater than next maintenance')
        return self

    model_config = ConfigDict(from_attributes=True)

class MaintenanceResponse(BaseModel):
    id: UUID
    last_date_maintenance: date
    next_date_maintenance: date

    model_config = ConfigDict(from_attributes=True)

