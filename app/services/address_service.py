from typing import Any, Dict, List, Optional

from geopy.distance import geodesic
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import logging
logger = logging.getLogger(__name__)
from app.models import Address
from app.schemas import AddressCreate, AddressUpdate


def create_address(db: Session, address: AddressCreate) -> Address:
    try:
        db_address = Address(**address.model_dump())
        db.add(db_address)
        db.commit()
        db.refresh(db_address)
        return db_address
    except SQLAlchemyError as exc:
        logger.error("Database error creating address", exc_info=exc)
        db.rollback()
        raise


def get_addresses(db: Session) -> List[Address]:
    try:
        return db.query(Address).all()
    except SQLAlchemyError as exc:
        logger.error("Database error fetching addresses", exc_info=exc)
        raise


def get_address_by_id(db: Session, address_id: str) -> Optional[Address]:
    try:
        return db.query(Address).filter(Address.id == address_id).first()
    except SQLAlchemyError as exc:
        logger.error("Database error fetching address %s", address_id, exc_info=exc)
        raise


def update_address(db: Session, address_id: str, address_data: AddressUpdate) -> Optional[Address]:
    address = get_address_by_id(db, address_id)
    if not address:
        return None

    update_data = address_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(address, key, value)

    try:
        db.commit()
        db.refresh(address)
        return address
    except SQLAlchemyError as exc:
        logger.error("Database error updating address %s", address_id, exc_info=exc)
        db.rollback()
        raise


def delete_address(db: Session, address_id: str) -> bool:
    address = get_address_by_id(db, address_id)
    if not address:
        return False

    try:
        db.delete(address)
        db.commit()
        return True
    except SQLAlchemyError as exc:
        logger.error("Database error deleting address %s", address_id, exc_info=exc)
        db.rollback()
        raise


def find_nearby_addresses(db: Session, latitude: float, longitude: float, distance_km: float) -> List[Dict[str, Any]]:
    addresses = get_addresses(db)
    nearby_addresses: List[Dict[str, Any]] = []

    for address in addresses:
        try:
            calculated_distance = geodesic(
                (latitude, longitude),
                (address.latitude, address.longitude),
            ).km
        except ValueError as exc:
            logger.warning("Invalid coordinates passed to geodesic: %s", exc)
            continue

        if calculated_distance <= distance_km:
            nearby_addresses.append(
                {
                    "id": address.id,
                    "street": address.street,
                    "city": address.city,
                    "state": address.state,
                    "country": address.country,
                    "distance_km": round(calculated_distance, 2),
                }
            )

    return nearby_addresses