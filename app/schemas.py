from datetime import datetime
from pydantic import BaseModel, Field


class AddressBase(BaseModel):
    street: str
    city: str
    state: str
    country: str

    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    default: bool = False


class AddressCreate(AddressBase):
    model_config = {
        "json_schema_extra": {
            "example": {
                "street": "500 Example Ave",
                "city": "Example City",
                "state": "EX",
                "country": "Exampleland",
                "latitude": 10.0,
                "longitude": 20.0,
                "default": False,
            }
        }
    }


class AddressUpdate(AddressBase):
    model_config = {
        "json_schema_extra": {
            "example": {
                "street": "500 Example Ave",
                "city": "Example City",
                "state": "EX",
                "country": "Exampleland",
                "latitude": 10.0,
                "longitude": 20.0,
                "default": False,
            }
        }
    }


class AddressResponse(AddressBase):
    id: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    default: bool = False

    class Config:
        from_attributes = True


class NearbyAddressResponse(AddressResponse):
    distance_km: float

    class Config:
        from_attributes = True