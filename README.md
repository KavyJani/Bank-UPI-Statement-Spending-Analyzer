# Bank / UPI Statement Spending Analyzer

An interactive **Streamlit + Pandas** dashboard that turns raw bank or UPI transaction CSVs into categorized spending insights, monthly burn trends, and anomaly alerts.

## Features
- **Auto-Categorization:** Keyword-based tagging for Food & Dining, Groceries, Transport, Rent, Utilities, Shopping, Subscriptions, and Investments.
- **Monthly Burn & Cashflow KPIs:** Tracks total income, total spend, average monthly burn, and net cashflow.
- **Unusual Spike Detection:** Flags outlier debit transactions using an adjustable z-score sensitivity slider.
- **Plain-English Insights Box:** Summarizes what your spending data actually means—not just raw charts.
- **Interactive Visuals:** Category breakdown donut chart and monthly burn bar chart powered by Plotly.
- **Instant Demo Mode:** Includes `sample_statement.csv` so anyone can explore the app immediately.

## Quickstart

### 1. Clone and install
```bash
git clone [https://github.com/](https://github.com/)<your-username>/upi-spending-analyzer.git
cd upi-spending-analyzer
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
