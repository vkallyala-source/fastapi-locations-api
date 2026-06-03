from typing import List, Optional

from geopy.distance import geodesic
from sqlalchemy.orm import Session

from app.models import Address
from app.schemas import AddressCreate, AddressUpdate


def create_address(
    db: Session,
    address: AddressCreate
) -> Address:
    payload = address.model_dump()

    # If the new address is marked as default, unset other defaults
    if payload.get("default"):
        db.query(Address).filter(Address.default == True).update({"default": False})

    db_address = Address(**payload)

    db.add(db_address)
    db.commit()
    db.refresh(db_address)

    return db_address


def get_addresses(db: Session) -> List[Address]:
    return db.query(Address).all()


def get_address_by_id(
    db: Session,
    address_id: str
) -> Optional[Address]:

    return (
        db.query(Address)
        .filter(Address.id == address_id)
        .first()
    )


def update_address(
    db: Session,
    address_id: str,
    address_data: AddressUpdate
) -> Optional[Address]:

    address = get_address_by_id(
        db,
        address_id
    )

    if not address:
        return None

    payload = address_data.model_dump()

    # If updating to default, unset other defaults first
    if payload.get("default"):
        db.query(Address).filter(Address.default == True, Address.id != address_id).update({"default": False})

    for key, value in payload.items():
        setattr(address, key, value)

    db.commit()
    db.refresh(address)

    return address


def delete_address(
    db: Session,
    address_id: str
) -> bool:

    address = get_address_by_id(
        db,
        address_id
    )

    if not address:
        return False

    db.delete(address)
    db.commit()

    return True


def find_nearby_addresses(
    db: Session,
    latitude: float,
    longitude: float,
    distance_km: float
):

    addresses = get_addresses(db)

    nearby_addresses = []

    for address in addresses:

        calculated_distance = geodesic(
            (latitude, longitude),
            (
                address.latitude,
                address.longitude
            )
        ).km

        if calculated_distance <= distance_km:

            nearby_addresses.append(
                {
                    "id": address.id,
                    "street": address.street,
                    "city": address.city,
                    "state": address.state,
                    "country": address.country,
                    "distance_km": round(
                        calculated_distance,
                        2
                    )
                }
            )

    return nearby_addresses