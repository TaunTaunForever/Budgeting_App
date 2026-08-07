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

# forecast is based on projected savings which is calculated as:
# starting balance + income transaction in the date range - expense transactions in the date range 
# - scheduled bill occurrences due in the date range
class ForecastRead(BaseModel):
    start_date: date
    end_date: date
    starting_balance: float
    income: float
    expenses: float
    scheduled_bills: float
    projected_savings: float