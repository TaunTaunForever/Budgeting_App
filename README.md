# Budgeting App

This workspace is a starter scaffold for a simple budgeting app that can grow from a small iPhone-friendly MVP into a richer experience.

## Goal for the first milestone
Build a simple app that can:
- add a transaction or receipt-like expense
- add recurring bills
- categorize each item
- show a basic monthly summary and projected savings

## Suggested learning path
1. Start with the backend API.
2. Make the API support transactions, bills, and a simple summary.
3. Create a SwiftUI app that calls those endpoints.
4. Add category suggestions later.

## Project structure
- backend/ - FastAPI API server
- frontend/ - place for your SwiftUI app later

## Backend setup
1. Create a Python virtual environment.
2. Install dependencies.
3. Run the API.

### Commands
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open:
- http://127.0.0.1:8000/docs for the interactive API docs

## Your first implementation tasks
1. Add a form in the app for entering a transaction.
2. Add a form for recurring bills.
3. Add a simple summary endpoint that combines transactions and bills.
4. Show the summary on the home screen.

## Keep the scope simple
Avoid bank sync, complex investment features, or advanced charts in the first version. The first win should be:
- quick input
- easy categories
- simple forecasting
