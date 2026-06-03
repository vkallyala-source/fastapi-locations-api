from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

import logging
logger = logging.getLogger(__name__)
from app.database import get_db
from app.schemas import (
    AddressCreate,
    AddressResponse,
    AddressUpdate,
    NearbyAddressResponse,
)
from app.services.address_service import (
    create_address as create_address_service,
    delete_address as delete_address_service,
    find_nearby_addresses as find_nearby_addresses_service,
    get_address_by_id as get_address_by_id_service,
    get_addresses as get_addresses_service,
    update_address as update_address_service,
)

router = APIRouter(prefix="/addresses", tags=["Addresses"])


@router.post(
    "/",
    response_model=AddressResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new address",
    description="Create a new address record and return the created object with UUID id values.",
)
def create_address(address: AddressCreate, db: Session = Depends(get_db)) -> AddressResponse:
    logger.info("Creating address")
    try:
        return create_address_service(db, address)
    except SQLAlchemyError as exc:
        logger.error("Failed to create address", exc_info=exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save address",
        )


@router.get(
    "/",
    response_model=List[AddressResponse],
    summary="List all addresses",
    description="Return a list of all stored addresses, with UUID ids and metadata.",
)
def get_addresses(db: Session = Depends(get_db)) -> List[AddressResponse]:
    logger.info("Fetching addresses")
    try:
        return get_addresses_service(db)
    except SQLAlchemyError as exc:
        logger.error("Failed to fetch addresses", exc_info=exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to fetch addresses",
        )




@router.get(
    "/nearby",
    response_model=List[NearbyAddressResponse],
    summary="Search nearby addresses",
    description="Find addresses within a distance radius (in km) of the given latitude/longitude.",
)
def get_nearby_addresses(
    latitude: float,
    longitude: float,
    distance: float,
    db: Session = Depends(get_db),
) -> List[NearbyAddressResponse]:
    logger.info("Searching nearby addresses")
    try:
        return find_nearby_addresses_service(db, latitude, longitude, distance)
    except SQLAlchemyError as exc:
        logger.error("Nearby address search failed", exc_info=exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to search nearby addresses",
        )


@router.get(
    "/{address_id}",
    response_model=AddressResponse,
    summary="Get address by ID",
    description="Fetch a single address by its UUID id.",
)
def get_address(address_id: str, db: Session = Depends(get_db)) -> AddressResponse:
    logger.info("Fetching address %s", address_id)
    try:
        address = get_address_by_id_service(db, address_id)
    except SQLAlchemyError as exc:
        logger.error("Failed to fetch address %s", address_id, exc_info=exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to fetch address",
        )

    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found",
        )
    return address


@router.put(
    "/{address_id}",
    response_model=AddressResponse,
    summary="Update an address",
    description="Update address fields by UUID id. Only provided fields are updated.",
)
def update_address(
    address_id: str,
    address: AddressUpdate,
    db: Session = Depends(get_db),
) -> AddressResponse:
    logger.info("Updating address %s", address_id)
    try:
        updated_address = update_address_service(db, address_id, address)
    except SQLAlchemyError as exc:
        logger.error("Failed to update address %s", address_id, exc_info=exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update address",
        )

    if not updated_address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found",
        )
    return updated_address


@router.delete(
    "/{address_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete an address",
    description="Delete an address record by UUID id.",
)
def delete_address(address_id: str, db: Session = Depends(get_db)) -> dict:
    logger.info("Deleting address %s", address_id)
    try:
        deleted = delete_address_service(db, address_id)
    except SQLAlchemyError as exc:
        logger.error("Failed to delete address %s", address_id, exc_info=exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to delete address",
        )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Address not found",
        )

    return {"message": "Address deleted successfully"}


@router.get(
    "/nearby",
    response_model=List[NearbyAddressResponse],
    summary="Search nearby addresses",
    description="Find addresses within a distance radius (in km) of the given latitude/longitude.",
)
def get_nearby_addresses(
    latitude: float,
    longitude: float,
    distance: float,
    db: Session = Depends(get_db),
) -> List[NearbyAddressResponse]:
    logger.info("Searching nearby addresses")
    try:
        return find_nearby_addresses_service(db, latitude, longitude, distance)
    except SQLAlchemyError as exc:
        logger.error("Nearby address search failed", exc_info=exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to search nearby addresses",
        )