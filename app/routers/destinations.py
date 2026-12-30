from __future__ import annotations
from typing import Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Destination

router = APIRouter(prefix="/api/destinations", tags=["destinations"])

class DestinationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    country: str
    lat: float
    lon: float
    budget_estimate: int
    climate: str
    popularity: str
    accommodation_type: str
    trip_goal: str
    departure_airports: list[str]
    typical_transfers: int
    logistics_mock: dict[str, Any]

@router.get("", response_model=list[DestinationOut])
def list_destinations(db: Session = Depends(get_db)) -> list[Destination]:
    stmt = select(Destination).order_by(Destination.id)
    return list(db.scalars(stmt).all())
