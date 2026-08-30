# api/v1/user/core/schemas.py

from ninja import Schema


class StateSchema(Schema):
    id: int
    name: str


class CitySchema(Schema):
    id: int
    name: str
    state_id: int
