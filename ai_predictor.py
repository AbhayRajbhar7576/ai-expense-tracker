import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

def analyze_and_predict(records: list[dict]) -> dict:
    if not records or len(records) < 2:
        total_spent = sum(float(r["amount"]) for r in records) if records else 0.0
        return {
            "total_spent": round(total_spent, 2),
            "category_breakdown": {},
            "predicted_next_expense": round(total_spent, 2),
            "smart_tip": "Add at least 2 expense entries so the AI model can analyze trends accurately."
        }

    df = pd.DataFrame(records)
    df["amount"] = df["amount"].astype(float)
    df["expense_date"] = pd.to_datetime(df["expense_date"])

    total_spent = float(df["amount"].sum())
    category_series = df.groupby("category")["amount"].sum().sort_values(ascending=False)
    category_breakdown = {k: round(float(v), 2) for k, v in category_series.items()}

    df["year_month"] = df["expense_date"].dt.to_period("M")
    monthly_df = df.groupby("year_month", as_index=False)["amount"].sum().sort_values("year_month")

    if len(monthly_df) >= 2:
        X = np.arange(len(monthly_df)).reshape(-1, 1)
        y = monthly_df["amount"].values

        model = LinearRegression()
        model.fit(X, y)

        next_month_idx = np.array([[len(monthly_df)]])
        predicted_val = float(model.predict(next_month_idx)[0])
        predicted_next_expense = max(0.0, round(predicted_val, 2))
    else:
        predicted_next_expense = round(float(df["amount"].mean()), 2)

    top_category = category_series.index[0]
    top_amount = float(category_series.iloc[0])
    share_pct = round((top_amount / total_spent) * 100, 1) if total_spent > 0 else 0.0

    smart_tip = (
        f"Highest spending is in '{top_category}' (₹{top_amount:.2f}, {share_pct}% of total). "
        f"Cutting 10% in '{top_category}' can save about ₹{(top_amount * 0.10):.2f}."
    )

    return {
        "total_spent": round(total_spent, 2),
        "category_breakdown": category_breakdown,
        "predicted_next_expense": predicted_next_expense,
        "smart_tip": smart_tip
    }