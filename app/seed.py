from __future__ import annotations
import json
from pathlib import Path
from app.db import SessionLocal, engine, init_db
from app.models import Base, Destination, Profile, Search, Trip

DATA_DIR = Path(__file__).resolve().parent / "data"

def _load_json(filename: str) -> list[dict]:
    with (DATA_DIR / filename).open("r", encoding="utf-8") as file:
        return json.load(file)

def seed() -> None:
    Base.metadata.drop_all(bind=engine)
    init_db()
    destinations_data = _load_json("destinations.json")
    profiles_data = _load_json("profiles.json")
    trips_count = 0
    searches_count = 0
    with SessionLocal() as db:
        destinations = [Destination(**item) for item in destinations_data]
        db.add_all(destinations)
        db.flush()
        dest_by_name = {dest.name: dest.id for dest in destinations}
        for item in profiles_data:
            profile_fields = {k: v for k, v in item.items() if k not in ("trips", "searches")}
            profile = Profile(**profile_fields)
            db.add(profile)
            db.flush()
            for trip in item.get("trips", []):
                dest_id = dest_by_name.get(trip["destination_name"])
                if dest_id is None:
                    raise ValueError(f"Nieznana destynacja w trips: {trip['destination_name']}")
                db.add(Trip(
                    profile_id=profile.id,
                    destination_id=dest_id,
                    year=trip["year"],
                    summary=trip.get("summary"),
                ))
                trips_count += 1
            for query in item.get("searches", []):
                db.add(Search(profile_id=profile.id, query_text=query))
                searches_count += 1
        db.commit()
    print(f"Seed OK: {len(destinations)} destynacji, {len(profiles_data)} profile, {trips_count} wyjazdów, {searches_count} wyszukiwań.")

if __name__ == "__main__":
    seed()
