from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Body

from sqlalchemy.orm import Session

from app.database import get_db
from app.logger import logger

from app.schemas import (
    AddressCreate,
    AddressUpdate
)

from app import crud

router = APIRouter(
    prefix="/addresses",
    tags=["Addresses"]
)


@router.post("/")
def create_address(
    address: AddressCreate = Body(
        ...,
        example={
            "street": "500 Example Ave",
            "city": "Example City",
            "state": "EX",
            "country": "Exampleland",
            "latitude": 10.0,
            "longitude": 20.0,
            "default": False,
        },
    ),
    db: Session = Depends(get_db)
):

    logger.info("Creating address")

    return crud.create_address(
        db,
        address
    )


@router.get("/")
def get_addresses(
    db: Session = Depends(get_db)
):

    logger.info("Fetching addresses")

    return crud.get_addresses(db)


@router.put("/{address_id}")
def update_address(
    address_id: str,
    address: AddressUpdate = Body(
        ...,
        example={
            "street": "500 Example Ave",
            "city": "Example City",
            "state": "EX",
            "country": "Exampleland",
            "latitude": 10.0,
            "longitude": 20.0,
            "default": False,
        },
    ),
    db: Session = Depends(get_db)
):

    logger.info(
        f"Updating address {address_id}"
    )

    updated_address = crud.update_address(
        db,
        address_id,
        address
    )

    if not updated_address:
        raise HTTPException(
            status_code=404,
            detail="Address not found"
        )

    return updated_address


@router.delete("/{address_id}")
def delete_address(
    address_id: str,
    db: Session = Depends(get_db)
):

    logger.info(
        f"Deleting address {address_id}"
    )

    deleted = crud.delete_address(
        db,
        address_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Address not found"
        )

    return {
        "message":
        "Address deleted successfully"
    }


@router.get("/nearby")
def get_nearby_addresses(
    latitude: float,
    longitude: float,
    distance: float,
    db: Session = Depends(get_db)
):

    logger.info(
        "Searching nearby addresses"
    )

    return crud.find_nearby_addresses(
        db,
        latitude,
        longitude,
        distance
    )