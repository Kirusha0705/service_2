from datetime import date
from uuid import UUID

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from testcontainers.community.postgres import PostgresContainer

from src.app import get_app
from src.dependencies import get_maintenance_service_read, get_maintenance_service_write
from src.infrastructure.base_model import Base
from src.infrastructure.unit_of_work import UnitOfWork
from src.maintenance.mapper import MaintenanceMapper
from src.maintenance.repo import MaintenanceRepo
from src.maintenance.schema import MaintenanceCreate, MaintenanceResponse
from src.maintenance.service import MaintenanceService


@pytest.fixture()
def postgres_container():
    with PostgresContainer("postgres:16", driver="asyncpg") as postgres:
        yield postgres

@pytest_asyncio.fixture()
async def engine(postgres_container):
    url = postgres_container.get_connection_url()
    engine = create_async_engine(url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()

@pytest.fixture()
def session_factory(engine):
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    return session_factory

@pytest.fixture(scope='function')
def uow(session_factory):
    return UnitOfWork(session_factory)

@pytest.fixture(scope='function')
def repo():
    return MaintenanceRepo

@pytest.fixture(scope='function')
def mapper():
    return MaintenanceMapper()

@pytest.fixture(scope='function')
def maintenance_service(uow, repo, mapper):
    maintenance_service = MaintenanceService(
        uow, repo, mapper
    )
    return maintenance_service


def maintenance_data_create(
        last_date_maintenance=date(2026, 11, 2),
        next_date_maintenance=date(2026, 12, 2)
) -> MaintenanceCreate:
    maintenance_data_create = MaintenanceCreate(
        last_date_maintenance=last_date_maintenance,
        next_date_maintenance=next_date_maintenance
    )
    return maintenance_data_create

def maintenance_data_response(
        id: UUID,
        last_date_maintenance=date(2026, 11, 2),
        next_date_maintenance=date(2026, 12, 2)
) -> MaintenanceResponse:
    maintenance_data_response = MaintenanceResponse(
        id=id,
        last_date_maintenance=last_date_maintenance,
        next_date_maintenance=next_date_maintenance
    )
    return maintenance_data_response


@pytest.fixture()
def app():
    return get_app()


@pytest_asyncio.fixture()
async def api_client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as client:
        yield client

@pytest.fixture()
def maintenance_service_override(app, maintenance_service):
    app.dependency_overrides[get_maintenance_service_read] = lambda: maintenance_service
    app.dependency_overrides[get_maintenance_service_write] = lambda: maintenance_service
    yield maintenance_service
    app.dependency_overrides.pop(get_maintenance_service_read, None)
    app.dependency_overrides.pop(get_maintenance_service_write, None)







