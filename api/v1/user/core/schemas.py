# api/v1/user/core/schemas.py

from ninja import Schema, ModelSchema

from apps.core_app.models import Image


class StateSchema(Schema):
    id: int
    name: str


class CitySchema(Schema):
    id: int
    name: str
    state_id: int


class UploadImageSchema(ModelSchema):
    class Meta:
        model = Image
        fields = ("image", "id")
