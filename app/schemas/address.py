from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class AddressBase(BaseModel):
    street: str
    city: str
    state: str
    country: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    default: bool = False


class AddressCreate(AddressBase):
    pass


class AddressUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    default: Optional[bool] = None


class AddressResponse(AddressBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime


class NearbyAddressResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    street: str
    city: str
    state: str
    country: str
    distance_km: float