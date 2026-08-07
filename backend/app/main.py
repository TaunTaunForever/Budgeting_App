from typing import List

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Bill, Transaction
from app.schemas import BillCreate, BillRead, TransactionCreate, TransactionRead, ForecastRead

from datetime import date, timedelta

from calendar import monthrange

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Budgeting App API", version="0.1.0")


# Helper Functions
def get_transaction_or_404(transaction_id: int, db: Session) -> Transaction:
    transaction = (db.query(Transaction).filter(Transaction.id == transaction_id).first())

    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")

    return transaction

def get_bill_or_404(bill_id: int, db: Session) -> Bill:
    bill = (db.query(Bill).filter(Bill.id == bill_id).first())

    if bill is None:
        raise HTTPException(status_code=404, detail="Bill not found")

    return bill

def add_months(current_date: date, months: int) -> date:
    month_index = current_date.month - 1 + months
    year = current_date.year + month_index //12
    month = month_index % 12 + 1
    day = min(current_date.day, monthrange(year, month)[1])

    return date(year, month, day)

def get_next_occurrence(due_date: date, recurrence: str) -> date:
    if recurrence == "weekly":
        return due_date + timedelta(weeks=1)
    
    elif recurrence == "biweekly":
        return due_date + timedelta(weeks=2)
    
    elif recurrence == "monthly":
        return add_months(due_date, 1)

    elif recurrence == "yearly":
        return add_months(due_date, 12)
    else:
        raise ValueError(f"Unsupported recurrence {recurrence}")

    
# API Endpoints
@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/transactions", response_model=TransactionRead)
def create_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db),
) -> Transaction:
    db_transaction = Transaction(**transaction.model_dump())
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

@app.get("/transactions", response_model=list[TransactionRead])
def list_transactions(
    db: Session = Depends(get_db),
) -> list[Transaction]:
    return db.query(Transaction).order_by(Transaction.date.desc()).all()

@app.post("/bills", response_model=BillRead)
def create_bill(bill: BillCreate, db: Session = Depends(get_db)) -> Bill:
    db_bill = Bill(**bill.model_dump())
    db.add(db_bill)
    db.commit()
    db.refresh(db_bill)
    return db_bill


@app.get("/bills", response_model=List[BillRead])
def list_bills(db: Session = Depends(get_db)) -> List[Bill]:
    return db.query(Bill).order_by(Bill.next_due_date.asc()).all()


@app.put("/transactions/{transaction_id}", response_model=TransactionRead)
def update_transaction(transaction_id: int, updated_transaction: TransactionCreate, db: Session = Depends(get_db)) -> Transaction:
    transaction = get_transaction_or_404(transaction_id, db)

    for key, value in updated_transaction.model_dump().items():
        setattr(transaction, key, value)

    db.commit()
    db.refresh(transaction)

    return transaction

@app.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)) -> dict:
    transaction = get_transaction_or_404(transaction_id, db)

    db.delete(transaction)
    db.commit()

    return {"message": "Transaction deleted"}

@app.put("/bills/{bill_id}", response_model=BillRead)
def update_bill(bill_id: int, updated_bill: BillCreate, db: Session = Depends(get_db)) -> Bill:
    bill = get_bill_or_404(bill_id, db)

    for key, value in updated_bill.model_dump().items():
        setattr(bill, key, value)

    db.commit()
    db.refresh(bill)

    return bill

@app.delete("/bills/{bill_id}")
def delete_bill(bill_id: int, db: Session = Depends(get_db)) -> dict:
    bill = get_bill_or_404(bill_id, db)

    db.delete(bill)
    db.commit()

    return {"message": "Bill deleted"}

@app.get("/forecast", response_model=ForecastRead)
def get_forecast(start_date: date, end_date: date, starting_balance:float = 0, db: Session = Depends(get_db)) -> ForecastRead:
    if start_date > end_date:
        raise HTTPException(status_code=400, detail="Start date must be before end date")

    transactions = db.query(Transaction).filter(Transaction.date >= start_date, Transaction.date <= end_date).all()

    income = sum(transaction.amount for transaction in transactions if transaction.kind == "income")
    expenses = sum(transaction.amount for transaction in transactions if transaction.kind == "expense")

    bills = (db.query(Bill).filter(Bill.next_due_date <= end_date).all())
    scheduled_bills = 0.0

    for bill in bills:
        occurrences_date = bill.next_due_date

        while occurrences_date < start_date:
            occurrences_date = get_next_occurrence(occurrences_date, bill.recurrence)

        while occurrences_date <= end_date:
            scheduled_bills += bill.amount

            occurrences_date = get_next_occurrence(occurrences_date, bill.recurrence)

    projected_savings = starting_balance + income - expenses - scheduled_bills

    return ForecastRead(start_date=start_date, end_date=end_date, starting_balance=starting_balance, income=income, \
                        expenses=expenses, scheduled_bills=scheduled_bills, projected_savings=projected_savings)

'''

@app.get("/summary")
def get_summary() -> dict:
    total_expenses = sum(item.amount for item in transactions if item.kind == "expense")
    total_income = sum(item.amount for item in transactions if item.kind == "income")
    upcoming_bills = sum(item.amount for item in bills)

    return {
        "total_expenses": total_expenses,
        "total_income": total_income,
        "upcoming_bills": upcoming_bills,
        "projected_savings": total_income - total_expenses - upcoming_bills,
    }

@app.put("/transactions/{transaction_id}", response_model=Transaction)
def update_transaction(transaction_id: int, updated_transaction: Transaction) -> Transaction:
    transaction = get_transaction_or_404(transaction_id)
    transaction.amount = updated_transaction.amount
    transaction.date = updated_transaction.date
    transaction.category = updated_transaction.category
    transaction.note = updated_transaction.note
    transaction.kind = updated_transaction.kind
    return transaction

@app.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int) -> dict:
    for index, transaction in enumerate(transactions):
        if transaction.id == transaction_id:
            transactions.pop(index)
            return {"message": "Transaction deleted"}
    raise HTTPException(status_code=404, detail="Transaction not found")

@app.put("/bills/{bill_id}", response_model=Bill)
def update_bill(bill_id: int, updated_bill: Bill) -> Bill:
    for index, bill in enumerate(bills):
        if bill.id == bill_id:
            updated_bill.id = bill_id
            bills[index] = updated_bill
            return updated_bill

    raise HTTPException(status_code=404, detail="Bill not found")

@app.delete("/bills/{bill_id}")
def delete_bill(bill_id: int) -> dict:
    for index, bill in enumerate(bills):
        if bill.id == bill_id:
            bills.pop(index)
            return {"message": "Bill deleted"}
    raise HTTPException(status_code=404, detail="Bill not found")
'''