from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TransactionBase(BaseModel):
    amount: float = Field(gt=0)
    date: date
    category: str
    note: str = ""
    kind: Literal["expense", "income"] = "expense"

class BillBase(BaseModel):
    name: str
    amount: float = Field(gt=0)
    recurrence: Literal["weekly", "biweekly", "monthly", "yearly"]
    next_due_date: date
    category: str

class TransactionCreate(TransactionBase):
    pass

class TransactionRead(TransactionBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

class BillCreate(BillBase):
    pass

class BillRead(BillBase):
    id: int

    model_config = ConfigDict(from_attributes=True)