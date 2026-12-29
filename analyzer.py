from __future__ import annotations

import pandas as pd

CATEGORY_RULES = {
    "Food & Dining": [
        "swiggy", "zomato", "restaurant", "cafe", "coffee", "pizza",
        "burger", "starbucks", "mcdonald", "domino", "dining",
    ],
    "Groceries": [
        "blinkit", "zepto", "instamart", "dmart", "bigbasket", "grocery", "supermarket",
    ],
    "Transport": [
        "uber", "ola", "rapido", "metro", "petrol", "fuel", "hp ", "bpcl", "irctc", "flight",
    ],
    "Rent & Housing": ["rent", "landlord", "maintenance", "broker"],
    "Utilities & Bills": [
        "electricity", "torrent", "water", "gas", "airtel", "jio", "broadband", "recharge", "bill",
    ],
    "Shopping": ["amazon", "flipkart", "myntra", "ajio", "zara", "mall", "electronics"],
    "Subscriptions": ["netflix", "spotify", "prime", "hotstar", "youtube", "icloud", "subscription"],
    "Investments": ["sip", "mutual fund", "groww", "zerodha", "ppf", "nps", "stock"],
    "Salary & Income": ["salary", "freelance", "dividend", "refund", "cashback"],
}


def categorize_description(description: str) -> str:
    """Assign a spending category based on merchant/description keywords."""
    text = str(description).lower()
    for category, keywords in CATEGORY_RULES.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Other"


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize columns, dates, amounts, and auto-categorize transactions."""
    data = df.copy()
    data.columns = [c.strip().lower() for c in data.columns]

    required = {"date", "description", "amount"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data = data.dropna(subset=["date"])

    data["amount"] = pd.to_numeric(
        data["amount"].astype(str).str.replace(",", "", regex=False).str.replace("₹", "", regex=False),
        errors="coerce",
    ).fillna(0.0)

    if "type" in data.columns:
        data["type"] = data["type"].astype(str).str.strip().str.title()
    else:
        data["type"] = data["amount"].apply(lambda x: "Credit" if x > 0 else "Debit")
        data["amount"] = data["amount"].abs()

    data["category"] = data["description"].apply(categorize_description)
    data["month"] = data["date"].dt.to_period("M").astype(str)
    return data.sort_values("date")


def find_spending_spikes(df: pd.DataFrame, z_threshold: float = 1.5) -> pd.DataFrame:
    """Flag unusually large debit transactions using a mean + z-score threshold."""
    debits = df[df["type"] == "Debit"].copy()
    if len(debits) < 3:
        return pd.DataFrame(columns=debits.columns)

    mean_amt = debits["amount"].mean()
    std_amt = debits["amount"].std(ddof=0)
    if std_amt == 0:
        return pd.DataFrame(columns=debits.columns)

    threshold = mean_amt + z_threshold * std_amt
    spikes = debits[debits["amount"] >= threshold].copy()
    spikes["baseline_avg"] = round(mean_amt, 2)
    return spikes.sort_values("amount", ascending=False)


def generate_insights(df: pd.DataFrame, spikes: pd.DataFrame) -> list[str]:
    """Produce plain-English takeaways explaining what the spending data means."""
    debits = df[df["type"] == "Debit"]
    credits = df[df["type"] == "Credit"]
    insights: list[str] = []

    if debits.empty:
        return ["No debit transactions found in the selected period."]

    total_spend = debits["amount"].sum()
    total_income = credits["amount"].sum()
    num_months = max(debits["month"].nunique(), 1)
    monthly_burn = total_spend / num_months

    if total_income > 0:
        savings_rate = ((total_income - total_spend) / total_income) * 100
        insights.append(
            f"Your average monthly burn is **₹{monthly_burn:,.0f}**, giving you an overall "
            f"savings rate of **{savings_rate:.1f}%**."
        )
    else:
        insights.append(f"Your average monthly burn is **₹{monthly_burn:,.0f}** across {num_months} month(s).")

    cat_totals = debits.groupby("category")["amount"].sum().sort_values(ascending=False)
    top_cat = cat_totals.index[0]
    top_pct = (cat_totals.iloc[0] / total_spend) * 100
    insights.append(
        f"**{top_cat}** is your biggest expense category at **₹{cat_totals.iloc[0]:,.0f}** "
        f"(**{top_pct:.1f}%** of total spending)."
    )

    if len(cat_totals) > 1:
        second_cat = cat_totals.index[1]
        second_pct = (cat_totals.iloc[1] / total_spend) * 100
        insights.append(
            f"**{second_cat}** is second at **₹{cat_totals.iloc[1]:,.0f}** ({second_pct:.1f}%)."
        )

    if not spikes.empty:
        biggest = spikes.iloc[0]
        insights.append(
            f"**{len(spikes)} unusual spike(s)** detected. Largest was "
            f"**{biggest['description']}** (**₹{biggest['amount']:,.0f}** on {biggest['date'].strftime('%Y-%m-%d')})."
        )
    else:
        insights.append("No unusual spending spikes were flagged—your outflows look steady.")

    return insights
