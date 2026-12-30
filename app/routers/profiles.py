from __future__ import annotations
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.db import get_db
from app.models import Interaction, Profile, Trip

router = APIRouter(prefix="/api/profiles", tags=["profiles"])

class TripOut(BaseModel):
    id: int
    destination_id: int
    destination_name: str
    country: str
    year: int
    summary: str | None

class SearchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    query_text: str
    created_at: datetime

class InteractionOut(BaseModel):
    id: int
    destination_id: int
    destination_name: str
    action: str
    created_at: datetime

class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    slug: str
    display_name: str
    is_demo: bool
    is_cold_start: bool
    budget: int | None
    departure_airport: str | None
    max_transfers: int | None
    popularity_pref: str | None
    trip_goal: str | None
    accommodation_pref: str | None
    climate_pref: str | None
    preference_notes: str | None
    updated_at: datetime

class ProfileDetailOut(ProfileOut):
    trips: list[TripOut]
    searches: list[SearchOut]
    interactions: list[InteractionOut]

@router.get("", response_model=list[ProfileOut])
def list_profiles(db: Session = Depends(get_db)) -> list[Profile]:
    stmt = select(Profile).order_by(Profile.id)
    return list(db.scalars(stmt).all())

@router.get("/{profile_id}", response_model=ProfileDetailOut)
def get_profile(profile_id: int, db: Session = Depends(get_db)) -> ProfileDetailOut:
    stmt = (
        select(Profile)
        .where(Profile.id == profile_id)
        .options(
            selectinload(Profile.trips).selectinload(Trip.destination),
            selectinload(Profile.searches),
            selectinload(Profile.interactions).selectinload(Interaction.destination),
        )
    )
    profile = db.scalar(stmt)
    if profile is None:
        raise HTTPException(status_code=404, detail="Nie znaleziono profilu")
    trips = [
        TripOut(
            id=trip.id,
            destination_id=trip.destination_id,
            destination_name=trip.destination.name,
            country=trip.destination.country,
            year=trip.year,
            summary=trip.summary,
        )
        for trip in sorted(profile.trips, key=lambda t: t.year, reverse=True)
    ]
    searches = sorted(profile.searches, key=lambda s: s.created_at, reverse=True)
    interactions = [
        InteractionOut(
            id=inter.id,
            destination_id=inter.destination_id,
            destination_name=inter.destination.name,
            action=inter.action,
            created_at=inter.created_at,
        )
        for inter in sorted(profile.interactions, key=lambda i: i.created_at, reverse=True)
    ]
    base = ProfileOut.model_validate(profile)
    return ProfileDetailOut(
        **base.model_dump(),
        trips=trips,
        searches=[SearchOut.model_validate(s) for s in searches],
        interactions=interactions,
    )
