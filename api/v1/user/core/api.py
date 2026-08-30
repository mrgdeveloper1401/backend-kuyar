# api/v1/user/core/api.py

from typing import List

from ninja import Router

from .schemas import CitySchema, StateSchema
from .selectors import (
    get_cities_by_state_service,
    get_states_service,
)

state_city_router = Router(tags=["state_city"])


@state_city_router.get(
    "/states",
    response=List[StateSchema],
)
def get_states(request):
    return get_states_service()


@state_city_router.get(
    "/states/{state_id}/cities",
    response=List[CitySchema],
)
def get_cities_by_state(request, state_id: int):
    return get_cities_by_state_service(state_id=state_id)
