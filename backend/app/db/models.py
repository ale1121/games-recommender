import uuid
import datetime as dt
from enum import Enum
from sqlalchemy import (
    String, Integer, Text, Date, DateTime, ForeignKey, Enum as SQLEnum, func
)
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.db import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    top_genres: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    platforms: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)

    feedback: Mapped[list["Feedback"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Game(Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    platforms: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    tags: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    genres: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)
    release_date: Mapped[dt.date] = mapped_column(
        Date, nullable=False, server_default=func.current_date()
    )
    review_count: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0", index=True
    )

    feedback: Mapped[list["Feedback"]] = relationship(
        back_populates="game", cascade="all, delete-orphan"
    )


class FeedbackType(str, Enum):
    LIKE = "like"
    DISLIKE = "dislike"


class Feedback(Base):
    __tablename__ = "feedback"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )

    game_id: Mapped[int] = mapped_column(
        ForeignKey("games.id", ondelete="CASCADE"), primary_key=True, index=True
    )

    type: Mapped[FeedbackType] = mapped_column(
        SQLEnum(FeedbackType, name="feedback_type"), nullable=False
    )

    timestamp: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="feedback")
    game: Mapped["Game"] = relationship(back_populates="feedback")
