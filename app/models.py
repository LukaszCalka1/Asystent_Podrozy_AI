from __future__ import annotations
from datetime import datetime, timezone
from typing import Any
from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

def _utcnow() -> datetime:
    return datetime.now(timezone.utc)

class Base(DeclarativeBase):
    pass

class Destination(Base):
    __tablename__ = "destinations"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    country: Mapped[str] = mapped_column(String(100))
    lat: Mapped[float]
    lon: Mapped[float]
    budget_estimate: Mapped[int]
    climate: Mapped[str] = mapped_column(String(100))
    popularity: Mapped[str] = mapped_column(String(50))  # niche / touristy
    accommodation_type: Mapped[str] = mapped_column(String(100))
    trip_goal: Mapped[str] = mapped_column(String(100))
    departure_airports: Mapped[list[str]] = mapped_column(JSON, default=list)
    typical_transfers: Mapped[int] = mapped_column(default=0)
    logistics_mock: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    trips: Mapped[list[Trip]] = relationship(back_populates="destination", cascade="all, delete-orphan")
    interactions: Mapped[list[Interaction]] = relationship(back_populates="destination", cascade="all, delete-orphan")

class Profile(Base):
    __tablename__ = "profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(200))
    is_demo: Mapped[bool] = mapped_column(default=False)
    is_cold_start: Mapped[bool] = mapped_column(default=False)
    budget: Mapped[int | None]
    departure_airport: Mapped[str | None] = mapped_column(String(100))
    max_transfers: Mapped[int | None]
    popularity_pref: Mapped[str | None] = mapped_column(String(50))
    trip_goal: Mapped[str | None] = mapped_column(String(100))
    accommodation_pref: Mapped[str | None] = mapped_column(String(100))
    climate_pref: Mapped[str | None] = mapped_column(String(100))
    preference_notes: Mapped[str | None] = mapped_column(Text, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)
    trips: Mapped[list[Trip]] = relationship(back_populates="profile", cascade="all, delete-orphan")
    searches: Mapped[list[Search]] = relationship(back_populates="profile", cascade="all, delete-orphan")
    interactions: Mapped[list[Interaction]] = relationship(back_populates="profile", cascade="all, delete-orphan")
    chat_messages: Mapped[list[ChatMessage]] = relationship(back_populates="profile", cascade="all, delete-orphan")

class Trip(Base):
    __tablename__ = "trips"
    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), index=True)
    destination_id: Mapped[int] = mapped_column(ForeignKey("destinations.id", ondelete="CASCADE"), index=True)
    year: Mapped[int]
    summary: Mapped[str | None] = mapped_column(Text)
    profile: Mapped[Profile] = relationship(back_populates="trips")
    destination: Mapped[Destination] = relationship(back_populates="trips")

class Search(Base):
    __tablename__ = "searches"
    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), index=True)
    query_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    profile: Mapped[Profile] = relationship(back_populates="searches")

class Interaction(Base):
    __tablename__ = "interactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), index=True)
    destination_id: Mapped[int] = mapped_column(ForeignKey("destinations.id", ondelete="CASCADE"), index=True)
    action: Mapped[str] = mapped_column(String(20))  # like / dislike / save
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    profile: Mapped[Profile] = relationship(back_populates="interactions")
    destination: Mapped[Destination] = relationship(back_populates="interactions")

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profiles.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(20))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    profile: Mapped[Profile] = relationship(back_populates="chat_messages")
