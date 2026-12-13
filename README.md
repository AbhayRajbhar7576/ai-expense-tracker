# AI Expense Tracker

A full-stack personal expense tracking web application built with **FastAPI**, **MySQL**, **Scikit-learn**, and a custom dark-gold dashboard UI.

## Features
- Add, view, and delete expenses backed by MySQL
- AI-powered spending analysis and next-expense prediction using Scikit-learn, Pandas, and NumPy
- Category-wise breakdown and smart saving tips
- Interactive web dashboard served via FastAPI

## Tech Stack
- **Backend:** FastAPI, Uvicorn, mysql-connector-python
- **Database:** MySQL
- **ML / Data:** Scikit-learn, Pandas, NumPy
- **Frontend:** HTML, CSS, JavaScript

## Setup & Run
1. Create and activate a virtual environment, then install dependencies:
   pip install -r requirements.txt
2. Configure your MySQL database connection and ensure the `expenses` table exists.
3. Start the server:
   uvicorn main:app --reload
