from datetime import date

from sqlalchemy import Date, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    amount: Mapped[float] = mapped_column(Float)
    date: Mapped[date] = mapped_column(Date)
    category: Mapped[str] = mapped_column(String)
    note: Mapped[str] = mapped_column(String, default="")
    kind: Mapped[str] = mapped_column(String, default="expense")

class Bill(Base):
    __tablename__ = "bills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String)
    amount: Mapped[float] = mapped_column(Float)
    recurrence: Mapped[str] = mapped_column(String)
    next_due_date: Mapped[date] = mapped_column(Date)
    category: Mapped[str] = mapped_column(String)
