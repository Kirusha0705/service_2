from uuid import UUID

from src.maintenance.model import MaintenanceModel
from src.unit_of_work import UnitOfWork
from src.maintenance.exceptions import ObjectNotFoundException, \
    MaintenanceConflictException
from src.maintenance.mapper import MaintenanceMapper
from src.maintenance.repo import MaintenanceRepo
from src.maintenance.schema import MaintenanceResponse, MaintenanceCreate


class MaintenanceService:

    def __init__(
            self,
            unit_of_work: UnitOfWork,
            maintenance_repo: type[MaintenanceRepo],
            maintenance_mapper: MaintenanceMapper
    ) -> None:

        self.unit_of_work = unit_of_work
        self.maintenance_repo = maintenance_repo
        self.maintenance_mapper = maintenance_mapper


    async def read_maintenance(
            self,
            maintenance_id: UUID
    ) -> MaintenanceResponse:
        async with self.unit_of_work:
            maintenance_model =  await self._read_entity_or_exception(id=maintenance_id)
            maintenance_schema = self.maintenance_mapper.map_to_schema(maintenance_model)
        return maintenance_schema


    async def create_maintenance(
            self,
            maintenance_data: MaintenanceCreate
    ) -> MaintenanceResponse:
        maintenance_model = self.maintenance_mapper.map_to_model(maintenance_data)
        async with (self.unit_of_work as uow):
            maintenance_repo = self.maintenance_repo(uow.session)
            saved_model = await maintenance_repo.create(maintenance_model)

            if saved_model is None:
                saved_model = await self._read_entity_or_exception(
                    idempotency_key=maintenance_model.idempotency_key
                )
                if self._has_conflict(maintenance_model, saved_model):
                    raise MaintenanceConflictException()

            maintenance_schema = self.maintenance_mapper.map_to_schema(saved_model)
        return maintenance_schema

    async def _read_entity_or_exception(self, **maintenance_data: UUID):
        maintenance_repo = self.maintenance_repo(self.unit_of_work.session)
        maintenance_model = await maintenance_repo.read_one_or_none(**maintenance_data)

        if maintenance_model is None:
            raise ObjectNotFoundException('Data of maintenance was not found')

        return maintenance_model

    def _has_conflict(
            self,
            maintenance_model: MaintenanceModel,
            saved_model: MaintenanceModel
    ) -> bool:
        requested = (maintenance_model.next_date_maintenance, maintenance_model.last_date_maintenance)
        saved = (saved_model.next_date_maintenance, saved_model.last_date_maintenance)

        return requested != saved
