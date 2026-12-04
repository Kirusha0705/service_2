from datetime import date

import pytest
from pydantic import ValidationError

from src.maintenance.schema import MaintenanceCreate
from tests.conftest import maintenance_data_create



def test_maintenance_data_validate():

    maintenance_data = MaintenanceCreate(
        last_date_maintenance=date(2021, 11, 2),
        next_date_maintenance=date(2021, 12, 2)
    )

    assert maintenance_data.last_date_maintenance == date(2021, 11, 2)
    assert maintenance_data.next_date_maintenance == date(2021, 12, 2)

@pytest.mark.parametrize('invalid_data', [
    date(2021, 11, 2),
    date(2021, 10, 2)]
)
def test_maintenance_data_invalid_body(invalid_data):


    with pytest.raises(ValidationError):
        MaintenanceCreate(
            last_date_maintenance=date(2021, 11, 2),
            next_date_maintenance=invalid_data
        )