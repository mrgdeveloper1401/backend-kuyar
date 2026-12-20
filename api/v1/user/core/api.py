# api/v1/user/core/api.py

from typing import List

from ninja import Router, Status, UploadedFile

from api.utils.exceptions import ParamsRequired
from .schemas import CitySchema, StateSchema, UploadImageSchema, SiteMapSchema
from .selectors import (
    get_cities_by_state_service,
    get_states_selector,
    site_map_selector,
    get_only_city,
    get_city_selector,
)
from .services import upload_image_services
from ..auth.api import extract_user_id

router = Router(tags=["v1_user_core"])


@router.get(
    "/states",
    response=List[StateSchema],
)
def get_states(request):
    states = get_states_selector()
    return Status(200, states)


@router.get(
    "/states/{state_id}/cities",
    response=List[CitySchema],
)
def get_cities_by_state(request, state_id: int):
    result = get_cities_by_state_service(state_id=state_id)
    return Status(200, result)


@router.get(
    "/states/cities/",
    response={200: CitySchema},
    summary="get city",
)
def get_only_cities(request, city_name: str | None = None, city_id: int | None = None):
    if not city_name and not city_id:
        raise ParamsRequired()
    result = get_only_city(city_name=city_name, city_id=city_id)
    return Status(200, result)


@router.get(
    "/states/cities_list/",
    response={200: List[CitySchema]},
    summary="get data cities list for use for selector",
)
def get_cities_list(request):
    result = get_city_selector()
    return Status(200, result)


@router.post(
    "/upload_image",
    response={201: UploadImageSchema},
    summary="Upload Image",
)
def upload_image(request, image: UploadedFile):
    user_id = extract_user_id(request)
    res = upload_image_services(user_id=user_id, image=image)
    return Status(201, res)


@router.get(
    "/site_map",
    response={200: List[SiteMapSchema]},
)
def site_map(request):
    # TODO, use caching
    res = site_map_selector()
    return Status(200, res)
