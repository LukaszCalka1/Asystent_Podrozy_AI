from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Profile
from app.schemas import RecommendationsRequest, RecommendationsResponse

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


@router.post("", response_model=RecommendationsResponse)
def create_recommendations(
    payload: RecommendationsRequest,
    db: Session = Depends(get_db),
) -> RecommendationsResponse:
    profile = db.get(Profile, payload.profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Nie znaleziono profilu")
    return RecommendationsResponse(recommendations=[])
