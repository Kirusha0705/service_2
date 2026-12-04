import uuid

import pytest
from docker.errors import NotFound
from pydantic import ValidationError
from sqlalchemy.orm.strategy_options import loader_unbound_fn

from src.maintenance.exceptions import ObjectNotFoundException
from tests.conftest import maintenance_data_response, maintenance_data_create


@pytest.mark.asyncio
async def test_read_maintenance_success(
        uow,
        mapper,
        repo,
        maintenance_service,
):

    maintenance_data = maintenance_data_create()
    maintenance_data_model = mapper.map_to_model(maintenance_data)

    async with uow:
        maintenance_repo = repo(uow.session)
        await maintenance_repo.create(maintenance_data_model)
        maintenance_id = maintenance_data_model.id

    expected_maintenance = maintenance_data_response(id=maintenance_id)

    result = await maintenance_service.read_maintenance(maintenance_id)

    assert result == expected_maintenance


@pytest.mark.asyncio
async def test_read_maintenance_not_found(maintenance_service):
    maintenance_id = uuid.uuid4()

    with pytest.raises(ObjectNotFoundException):
        await maintenance_service.read_maintenance(maintenance_id)


@pytest.mark.asyncio
async def test_create_maintenance_success(maintenance_service, repo, uow, mapper):

    data_for_create = maintenance_data_create()

    result = await maintenance_service.create_maintenance(data_for_create)

    data_for_response = maintenance_data_response(id=result.id)

    async with uow:
        maintenance_repo = repo(uow.session)
        data_from_db = await maintenance_repo.read_one_or_none(id=result.id)
        assert data_from_db is not None
        data_from_db_schema = mapper.map_to_schema(data_from_db)

    assert result == data_for_response
    assert result == data_from_db_schema

