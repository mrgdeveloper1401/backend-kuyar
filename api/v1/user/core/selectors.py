# api/v1/user/core/selector.py

from typing import List

from ninja.errors import HttpError

from apps.core_app.models import State, City
from .schemas import CitySchema, StateSchema


def get_states_service() -> List[StateSchema]:
    states = State.objects.filter(
        is_active=True,
        is_deleted=False,
    ).order_by("name")

    return [
        StateSchema(
            id=state.id,
            name=state.name,
        )
        for state in states
    ]


def get_cities_by_state_service(
    *,
    state_id: int,
) -> List[CitySchema]:
    state = State.objects.filter(
        id=state_id,
        is_active=True,
        is_deleted=False,
    ).first()

    if not state:
        raise HttpError(404, "استان موردنظر یافت نشد.")

    cities = City.objects.filter(
        state=state,
        is_active=True,
        is_deleted=False,
    ).order_by("name")

    return [
        CitySchema(
            id=city.id,
            name=city.name,
            state_id=city.state_id,
        )
        for city in cities
    ]
