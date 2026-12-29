import pandas as pd
from analyzer import categorize_description, clean_transactions, find_spending_spikes


def test_categorize_description():
    assert categorize_description("UPI/Swiggy Food Delivery") == "Food & Dining"
    assert categorize_description("Electricity Bill Torrent Power") == "Utilities & Bills"
    assert categorize_description("Mutual Fund SIP Groww") == "Investments"
    assert categorize_description("Random Local Shop") == "Other"


def test_clean_and_spike_detection():
    raw = pd.DataFrame(
        [
            {"Date": "2026-10-01", "Description": "Swiggy", "Amount": "400", "Type": "Debit"},
            {"Date": "2026-10-02", "Description": "Uber", "Amount": "200", "Type": "Debit"},
            {"Date": "2026-10-03", "Description": "Zomato", "Amount": "350", "Type": "Debit"},
            {"Date": "2026-10-04", "Description": "Blinkit", "Amount": "500", "Type": "Debit"},
            {"Date": "2026-10-05", "Description": "Amazon Laptop", "Amount": "15000", "Type": "Debit"},
        ]
    )
    cleaned = clean_transactions(raw)
    assert len(cleaned) == 5
    assert "category" in cleaned.columns

    spikes = find_spending_spikes(cleaned, z_threshold=1.5)
    assert len(spikes) == 1
    assert spikes.iloc[0]["description"] == "Amazon Laptop"
