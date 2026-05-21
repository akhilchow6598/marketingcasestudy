import os
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
EXPORT_PATH = BASE_DIR / "marketing_data.xlsx"


def generate_marketing_data(n_rows: int = 500) -> pd.DataFrame:
    """Generate a realistic marketing campaign dataset with synthetic performance metrics."""
    np.random.seed(42)

    platforms = ["Meta", "Google", "LinkedIn"]
    audience_segments = [
        "Tech Bros 25-34",
        "Soccer Moms",
        "SaaS Founders",
        "Retail Shoppers",
        "Healthcare Pros",
        "Luxury Buyers",
        "Budget Conscious",
        "Eco Enthusiasts",
        "Travel Addicts",
        "Foodies",
    ]
    creatives = [
        "Spring Sale Blast",
        "New Product Launch",
        "Trust-Building Story",
        "Limited-Time Offer",
        "Social Proof Carousel",
    ]

    rows = []
    for i in range(n_rows):
        platform = np.random.choice(platforms, p=[0.45, 0.40, 0.15])
        audience = np.random.choice(audience_segments)
        creative = np.random.choice(creatives)
        spend = np.random.uniform(200, 3500)
        impressions = int(spend * np.random.uniform(20, 45))
        ctr = np.random.uniform(0.003, 0.045)
        clicks = max(int(impressions * ctr), 1)
        conversion_rate = np.random.uniform(0.02, 0.12)
        conversions = max(int(clicks * conversion_rate), 1)

        # Intentionally degrade a few segments
        if audience in ["Tech Bros 25-34", "Soccer Moms", "Budget Conscious"]:
            ctr *= np.random.uniform(0.15, 0.35)
            conversion_rate *= np.random.uniform(0.10, 0.40)
            clicks = max(int(impressions * ctr), 1)
            conversions = max(int(clicks * conversion_rate), 1)

        cpa = spend / conversions
        revenue = conversions * np.random.uniform(40, 120)
        roas = revenue / spend

        rows.append(
            {
                "Campaign ID": f"CMP-{1000 + i}",
                "Platform": platform,
                "Audience Segment": audience,
                "Ad Creative Name": creative,
                "Spend": round(spend, 2),
                "Impressions": impressions,
                "Clicks": clicks,
                "Conversions": conversions,
                "CTR": round(clicks / impressions, 5),
                "CPA": round(cpa, 2),
                "ROAS": round(roas, 2),
            }
        )

    df = pd.DataFrame(rows)
    return df


def load_or_generate_marketing_data() -> pd.DataFrame:
    """Load the marketing dataset from Excel, or generate and export it if missing."""
    if EXPORT_PATH.exists():
        df = pd.read_excel(EXPORT_PATH)
    else:
        df = generate_marketing_data(500)
        df.to_excel(EXPORT_PATH, index=False)
    return df


if __name__ == "__main__":
    df = generate_marketing_data()
    df.to_excel(EXPORT_PATH, index=False)
    print(f"Generated dummy marketing data at {EXPORT_PATH}")
