from uuid import UUID

from fastapi import APIRouter
from fastapi.params import Path
from starlette import status

from src.dependencies import MaintenanceServiceReadDep, MaintenanceServiceWriteDep
from src.maintenance.schema import MaintenanceCreate, MaintenanceResponse

router = APIRouter(prefix='/maintenance', tags=['Техническое обслуживание'])


@router.get('/{maintenance_id}', response_model=MaintenanceResponse)
async def read_maintenance(
        maintenance_service: MaintenanceServiceReadDep,
        maintenance_id: UUID = Path(description='ID дат технического обслуживания')
):
    return await maintenance_service.read_maintenance(maintenance_id)

@router.post('', response_model=MaintenanceResponse, status_code=status.HTTP_201_CREATED)
async def create_maintenance(
        maintenance_data: MaintenanceCreate,
        maintenance_service: MaintenanceServiceWriteDep,
):
    return await maintenance_service.create_maintenance(maintenance_data)
