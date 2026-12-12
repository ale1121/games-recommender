import datetime as dt
from enum import Enum
from sqlalchemy import (
    String, Integer, Text, Date, DateTime, ForeignKey, Enum as SQLEnum, func,
    BigInteger, Identity
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.db import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    platforms: Mapped[list[str]] = mapped_column(ARRAY(String), default=list)

    feedback: Mapped[list["Feedback"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Game(Base):
    __tablename__ = "games"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(start=5_000_000), primary_key=True
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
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

    user_id: Mapped[int] = mapped_column(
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


class UserGenreScore(Base):
    __tablename__ = "user_genre_scores"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    genre: Mapped[str] = mapped_column(String, nullable=False, primary_key=True)
    score: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
