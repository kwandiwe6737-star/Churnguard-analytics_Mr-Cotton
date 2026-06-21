"""
Customer Churn Data Generator for Apex Retail
Author: Kwandiwe Sqangwe
"""

import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
from pathlib import Path

np.random.seed(42)
random.seed(42)
fake = Faker()


def generate_churn_data(n_customers: int = 3000) -> pd.DataFrame:
    data = []

    provinces = ["Gauteng", "Western Cape", "KwaZulu-Natal", "Eastern Cape",
                 "Free State", "Mpumalanga", "Limpopo", "North West", "Northern Cape"]
    contract_types = ["Month-to-Month", "12-Month", "24-Month"]
    churn_reasons = ["Price too high", "Poor customer service", "Found better alternative",
                     "Product quality issues", "Moved to new area", "Contract ended",
                     "Competitor promotion", "Billing problems"]

    for i in range(n_customers):
        join_date = fake.date_between(start_date="-6y", end_date="today")
        join_date = pd.to_datetime(join_date)

        days_since_last = np.random.randint(5, 450)
        last_purchase = datetime.now() - timedelta(days=days_since_last)
        tenure_months = max(1, int((datetime.now() - join_date).days / 30))

        province = random.choice(provinces)
        contract_type = random.choice(contract_types)
        monthly_spend = round(max(150, min(np.random.normal(680, 380), 2800)), 2)
        total_spend = round(monthly_spend * tenure_months * np.random.uniform(0.8, 1.2), 2)
        support_tickets = int(np.random.poisson(2.8))

        churn_prob = 0.17
        if contract_type == "Month-to-Month":
            churn_prob += 0.25
        if support_tickets >= 6:
            churn_prob += 0.18
        if monthly_spend < 350:
            churn_prob += 0.12
        if tenure_months < 7:
            churn_prob += 0.20
        if province in ["Eastern Cape", "Limpopo"]:
            churn_prob += 0.07

        churn = "Yes" if random.random() < churn_prob else "No"
        churn_reason = random.choice(churn_reasons) if churn == "Yes" else None

        data.append({
            "customer_id": f"CUST{str(i + 1).zfill(6)}",
            "join_date": join_date.strftime("%Y-%m-%d"),
            "last_purchase_date": last_purchase.strftime("%Y-%m-%d"),
            "tenure_months": tenure_months,
            "province": province,
            "contract_type": contract_type,
            "monthly_spend": monthly_spend,
            "total_spend": total_spend,
            "support_tickets": support_tickets,
            "churn": churn,
            "churn_reason": churn_reason
        })

    df = pd.DataFrame(data)

    def get_segment(row):
        if row["churn"] == "Yes":
            return "Churned"
        elif row["monthly_spend"] > 950 and row["tenure_months"] > 18:
            return "High-Value Loyal"
        elif row["tenure_months"] < 6:
            return "New Customer"
        elif row["support_tickets"] >= 5:
            return "At Risk - High Support"
        else:
            return "Regular Customer"

    df["customer_segment"] = df.apply(get_segment, axis=1)
    return df


if __name__ == "__main__":
    print("Generating Apex Retail customer data...")

    # === ROBUST PATH HANDLING ===
    # This works no matter where you run the script from
    script_dir = Path(__file__).parent          # Folder where data_generator.py is located
    data_dir = script_dir / "data"              # Create 'data' folder next to the script
    data_dir.mkdir(parents=True, exist_ok=True) # Create folder if it doesn't exist

    df = generate_churn_data(n_customers=3000)
    output_path = data_dir / "apex_customers.csv"
    df.to_csv(output_path, index=False)

    print(f"✅ Data generated successfully!")
    print(f"📁 Saved to: {output_path}")
    print(f"📊 Total customers: {len(df)}")
    churn_rate = (df["churn"] == "Yes").sum() / len(df)
    print(f"📉 Overall churn rate: {churn_rate:.1%}")
    print("\nFirst 8 rows:")
    print(df.head(8).to_string())