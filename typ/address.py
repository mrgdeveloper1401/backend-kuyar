# typ/address.py
from typing import TypedDict, Literal


class PostalAddress(TypedDict):
    province: str
    city: str
    town: str
    district: str
    street: str
    street2: str | None
    number: str
    floor: str | None
    side_floor: str | None
    building_name: str | None
    description: str | None


class PostalInquiryData(TypedDict, total=False):
    address: PostalAddress


class PostalInquiryBody(TypedDict):
    data: PostalInquiryData
    message: str
    error_code: str | None


class PostalInquiryResponse(TypedDict):
    response_body: PostalInquiryBody
    result: Literal[1, 6]
