import uuid
from datetime import date

import pytest
from docker.errors import NotFound

from src.maintenance.exceptions import ObjectNotFoundException
from tests.conftest import maintenance_data_create, maintenance_data_response


@pytest.mark.asyncio
async def test_read_maintenance_success(api_client, maintenance_service_override, uow, repo, mapper):

    data_for_create = maintenance_data_create()
    model = mapper.map_to_model(data_for_create)
    async with uow:
        maintenance_repo = repo(uow.session)
        maintenance_model = await maintenance_repo.create(model)
        maintenance_id = maintenance_model.id

    data_for_response = maintenance_data_response(id=maintenance_id)

    data_for_response_json =data_for_response.model_dump(mode='json')

    response = await api_client.get(f'/maintenance/{maintenance_id}')
    assert response.status_code == 200
    assert response.json() == data_for_response_json

@pytest.mark.asyncio
async def test_read_maintenance_not_found(api_client, maintenance_service_override):
    maintenance_id = uuid.uuid4()

    response = await api_client.get(f'/maintenance/{maintenance_id}')
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_create_maintenance_success(api_client, maintenance_service_override):
    data_for_create = maintenance_data_create()

    response = await api_client.post('/maintenance', json=data_for_create.model_dump(mode='json'))

    expected_data = maintenance_data_response(id=response.json()['id'])
    expected_data_json = expected_data.model_dump(mode='json')

    assert response.status_code == 201
    assert response.json() == expected_data_json

@pytest.mark.asyncio
async def test_create_maintenance_invalid_body(api_client, maintenance_service_override):
    data_for_create = {
        'last_date_maintenance':'2026-11-02',
        'next_date_maintenance':'incorrect_field',
    }

    response = await api_client.post('/maintenance', json=data_for_create)

    assert response.status_code == 422



