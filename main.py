import os
from datetime import date
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from ai_predictor import analyze_and_predict
from database import get_db_connection

app = FastAPI(title="AI Expense Tracker API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=50)
    amount: float = Field(..., gt=0)
    expense_date: date

class ExpenseUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    amount: Optional[float] = Field(None, gt=0)
    expense_date: Optional[date] = None

@app.get("/")
def serve_ui():
    ui_path = os.path.join("static", "index.html")
    if os.path.exists(ui_path):
        return FileResponse(ui_path)
    return {"status": "ok", "message": "AI Expense Tracker Backend is running"}

@app.post("/expenses", status_code=201)
def add_expense(expense: ExpenseCreate):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    try:
        cursor = conn.cursor()
        query = """
            INSERT INTO expenses (title, category, amount, expense_date)
            VALUES (%s, %s, %s, %s)
        """
        values = (expense.title.strip(), expense.category.strip(), expense.amount, expense.expense_date)
        cursor.execute(query, values)
        conn.commit()
        return {"message": "Expense added successfully", "id": cursor.lastrowid}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

@app.get("/expenses")
def get_expenses():
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, title, category, amount, expense_date, created_at FROM expenses ORDER BY expense_date DESC, id DESC")
        rows = cursor.fetchall()
        for row in rows:
            row["amount"] = float(row["amount"])
            row["expense_date"] = str(row["expense_date"])
            row["created_at"] = str(row["created_at"])
        return {"expenses": rows, "count": len(rows)}
    finally:
        cursor.close()
        conn.close()

@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, expense: ExpenseUpdate):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM expenses WHERE id = %s", (expense_id,))
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Expense not found")

        updated_title = expense.title.strip() if expense.title is not None else existing["title"]
        updated_category = expense.category.strip() if expense.category is not None else existing["category"]
        updated_amount = expense.amount if expense.amount is not None else float(existing["amount"])
        updated_date = expense.expense_date if expense.expense_date is not None else existing["expense_date"]

        update_query = """
            UPDATE expenses
            SET title = %s, category = %s, amount = %s, expense_date = %s
            WHERE id = %s
        """
        cursor.execute(update_query, (updated_title, updated_category, updated_amount, updated_date, expense_id))
        conn.commit()
        return {"message": "Expense updated successfully", "id": expense_id}
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Expense not found")
        return {"message": "Expense deleted successfully", "id": expense_id}
    finally:
        cursor.close()
        conn.close()

@app.get("/insights")
def get_ai_insights():
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, title, category, amount, expense_date FROM expenses ORDER BY expense_date ASC")
        rows = cursor.fetchall()
        return analyze_and_predict(rows)
    finally:
        cursor.close()
        conn.close()