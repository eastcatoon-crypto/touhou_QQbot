from sqlalchemy import Column, Integer, String, DateTime, BigInteger, func
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, unique=True, nullable=False)
    nickname = Column(String(64), default="")
    points = Column(Integer, default=0)
    sign_streak = Column(Integer, default=0)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class SignRecord(Base):
    __tablename__ = "sign_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    sign_date = Column(String(10), nullable=False)
    points_earned = Column(Integer, default=0)
    created_at = Column(DateTime, default=func.now())


class SpellCard(Base):
    __tablename__ = "spellcards"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    owner = Column(String(64), default="")
    difficulty = Column(String(32), default="")
    comment = Column(String(256), default="")
    game = Column(String(64), default="")
