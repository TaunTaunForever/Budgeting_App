"""Integration tests for the budgeting API's core forecasting flow."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client(tmp_path) -> Generator[TestClient, None, None]:
    """Provide a client backed by a fresh SQLite database for each test."""
    database_path = tmp_path / "test_budgeting.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def create_transaction(client: TestClient, **overrides: object) -> dict:
    payload = {
        "amount": 100.00,
        "date": "2026-08-10",
        "category": "Income",
        "note": "Test transaction",
        "kind": "income",
    }
    payload.update(overrides)

    response = client.post("/transactions", json=payload)
    assert response.status_code == 200
    return response.json()


def create_bill(client: TestClient, **overrides: object) -> dict:
    payload = {
        "name": "Test bill",
        "amount": 100.00,
        "recurrence": "monthly",
        "next_due_date": "2026-08-01",
        "category": "Test",
    }
    payload.update(overrides)

    response = client.post("/bills", json=payload)
    assert response.status_code == 200
    return response.json()


def test_create_transaction_assigns_an_id(client: TestClient) -> None:
    transaction = create_transaction(client)

    assert transaction["id"] == 1
    assert transaction["amount"] == 100.00
    assert transaction["kind"] == "income"


def test_create_bill_assigns_an_id(client: TestClient) -> None:
    bill = create_bill(client)

    assert bill["id"] == 1
    assert bill["name"] == "Test bill"
    assert bill["recurrence"] == "monthly"


def test_forecast_counts_monthly_bill_for_each_occurrence(client: TestClient) -> None:
    create_bill(client, name="Rent", amount=1000.00, next_due_date="2026-08-01")

    response = client.get(
        "/forecast",
        params={
            "start_date": "2026-08-01",
            "end_date": "2026-10-31",
            "starting_balance": 0,
        },
    )

    assert response.status_code == 200
    forecast = response.json()
    assert forecast["income"] == 0
    assert forecast["expenses"] == 0
    assert forecast["scheduled_bills"] == 3000.00
    assert forecast["projected_savings"] == -3000.00


def test_forecast_rejects_an_invalid_date_range(client: TestClient) -> None:
    response = client.get(
        "/forecast",
        params={
            "start_date": "2026-09-01",
            "end_date": "2026-08-31",
            "starting_balance": 0,
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Start date must be before end date"


def test_delete_missing_transaction_returns_404(client: TestClient) -> None:
    response = client.delete("/transactions/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction not found"
