from typing import Literal

from pydantic import BaseModel, Field

DepartureAirport = Literal[
    "WAW",  # Warszawa Chopina
    "WMI",  # Warszawa Modlin
    "RDO",  # Warszawa-Radom
    "KRK",  # Kraków-Balice
    "GDN",  # Gdańsk
    "KTW",  # Katowice-Pyrzowice
    "WRO",  # Wrocław
    "POZ",  # Poznań-Ławica
    "RZE",  # Rzeszów-Jasionka
    "SZZ",  # Szczecin-Goleniów
    "LCJ",  # Łódź
    "LUZ",  # Lublin
    "BZG",  # Bydgoszcz
    "IEG",  # Zielona Góra-Babimost
    "SZY",  # Olsztyn-Mazury
]
PopularityPref = Literal["niche", "touristy"]
TripGoal = Literal["wypoczynek", "zwiedzanie", "aktywny"]
AccommodationPref = Literal["hotel", "all-inclusive", "apartament", "pensjonat", "hostel"]
ClimatePref = Literal["ciepły", "umiarkowany", "chłodny", "tropikalny"]


class OnboardingRequest(BaseModel):
    profile_id: int = Field(..., ge=1)
    budget: int = Field(..., ge=200, le=20000, description="Orientacyjny budżet w PLN")
    departure_airport: DepartureAirport
    max_transfers: int = Field(..., ge=0, le=3)
    popularity_pref: PopularityPref
    trip_goal: TripGoal
    accommodation_pref: AccommodationPref
    climate_pref: ClimatePref


class RecommendationsRequest(BaseModel):
    profile_id: int = Field(..., ge=1)


class RecommendationOut(BaseModel):
    destination_id: int
    name: str
    lat: float
    lon: float
    budget_fit: str
    choice_type: Literal["known", "unexpected"]
    justification: str
    climate: str
    budget_estimate: int
    tag: str | None = None


class RecommendationsResponse(BaseModel):
    recommendations: list[RecommendationOut]
