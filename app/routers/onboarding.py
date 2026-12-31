from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Profile
from app.routers.profiles import ProfileOut
from app.schemas import OnboardingRequest

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


@router.post("", response_model=ProfileOut)
def complete_onboarding(payload: OnboardingRequest, db: Session = Depends(get_db)) -> Profile:
    profile = db.get(Profile, payload.profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Nie znaleziono profilu")
    if not profile.is_cold_start:
        raise HTTPException(
            status_code=400,
            detail="Onboarding jest dostępny tylko dla pustego profilu cold-start",
        )

    profile.budget = payload.budget
    profile.departure_airport = payload.departure_airport
    profile.max_transfers = payload.max_transfers
    profile.popularity_pref = payload.popularity_pref
    profile.trip_goal = payload.trip_goal
    profile.accommodation_pref = payload.accommodation_pref
    profile.climate_pref = payload.climate_pref
    profile.is_cold_start = False

    db.commit()
    db.refresh(profile)
    return profile
