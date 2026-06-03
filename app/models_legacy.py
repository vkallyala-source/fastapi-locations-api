from uuid import uuid4
from datetime import datetime

from sqlalchemy import Column, String, Float, DateTime, Boolean

from app.database import Base


class Address(Base):
    __tablename__ = "addresses"

    # Use UUID4 strings for IDs to be portable across backends
    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()), index=True)

    street = Column(String, nullable=False)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    country = Column(String, nullable=False)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Mark this address as the user's default address
    default = Column(Boolean, default=False, nullable=False)