# api/v1/user/core/api.py

from typing import List

from ninja import Router, Status

from .schemas import CitySchema, StateSchema
from .selectors import (
    get_cities_by_state_service,
    get_states_selector,
)

state_city_router = Router(tags=["state_city"])


@state_city_router.get(
    "/states",
    response=List[StateSchema],
)
def get_states(request):
    states = get_states_selector()
    return Status(200, states)


@state_city_router.get(
    "/states/{state_id}/cities",
    response=List[CitySchema],
)
def get_cities_by_state(request, state_id: int):
    result = get_cities_by_state_service(state_id=state_id)
    return Status(200, result)
