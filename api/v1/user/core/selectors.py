# api/v1/user/core/selector.py

from typing import List

from django.core.cache import cache
from django.shortcuts import get_object_or_404
from ninja.errors import HttpError

from apps.core_app.models import State, City, SiteMap
from .schemas import CitySchema, StateSchema

CITY_LIST_KEY = "cities:active:v1"
CITY_LIST_TTL = 60 * 60 * 24  # یک روز


def get_states_selector() -> list[StateSchema]:
    cache_key = "state_list"
    get_cache_data = cache.get(cache_key)
    if get_cache_data:
        return get_cache_data

    states = list(
        State.objects.filter(
            is_active=True,
        )
        .order_by("name")
        .values("id", "name")
    )

    cache.set(cache_key, states)

    return states


def get_cities_by_state_service(
    *,
    state_id: int,
) -> List[CitySchema]:
    cache_key = f"city_list_state_id:{state_id}"
    get_cache_data = cache.get(cache_key)
    if get_cache_data:
        return get_cache_data

    state = (
        State.objects.filter(
            id=state_id,
            is_active=True,
        )
        .only("id")
        .first()
    )

    if not state:
        raise HttpError(404, "استان موردنظر یافت نشد.")

    cities = list(
        City.objects.filter(
            state=state,
            is_active=True,
        )
        .order_by("name")
        .values("id", "name", "state_id")
    )

    if len(cities) == 0:
        raise HttpError(404, "برای استان موردنظر شهری یافت نشد")

    cache.set(cache_key, cities)

    return cities


def site_map_selector():
    """site map queryset"""
    return SiteMap.objects.filter(is_active=True).defer("is_deleted", "deleted_at")


def get_only_city(city_name: str, city_id):
    """get city by search by name"""
    if city_name:
        return get_object_or_404(City, name=city_name, is_active=True)
    elif city_id:
        return get_object_or_404(City, id=city_id, is_active=True)
    else:
        return get_object_or_404(State, id=city_id, is_active=True, name=city_name)


def get_city_selector() -> list[dict]:
    cached = cache.get(CITY_LIST_KEY)
    if cached is not None:
        return cached

    cities = list(
        City.objects.filter(is_active=True)
        .defer("is_deleted", "deleted_at")
        .values("id", "name", "state_id")
        .order_by("name")
    )
    cache.set(CITY_LIST_KEY, cities, CITY_LIST_TTL)
    return cities
