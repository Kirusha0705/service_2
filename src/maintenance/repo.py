from sqlalchemy.dialects.postgresql import insert
from src.base_repo import BaseRepository
from src.maintenance.model import MaintenanceModel


class MaintenanceRepo(BaseRepository):
    model = MaintenanceModel

    async def create(self, data: MaintenanceModel) -> MaintenanceModel | None:
        stmt = (
            insert(self.model).
            values(
                idempotency_key=data.idempotency_key,
                last_date_maintenance=data.last_date_maintenance,
                next_date_maintenance=data.next_date_maintenance
            ).
            on_conflict_do_nothing(index_elements=['idempotency_key']).
            returning(self.model)
        )

        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


