# Agentic Campaign Optimization Engine

This Streamlit workshop application demonstrates how an autonomous marketing agent can monitor campaign performance, identify weak segments, optimize creative, and reallocate budget.

## Features

- Automatically generates a realistic marketing dataset with 500+ rows
- Exports the dataset to `marketing_data.xlsx`
- Dashboard with spend, conversions, and platform-level metrics
- Anomaly detection highlighting underperforming audience segments
- Simulated AI agent creative optimization with generated ad copy recommendations
- Budget reallocation engine showing current and recommended allocations

## Run the app

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files

- `app.py` - Streamlit application entrypoint
- `data.py` - Dummy data generation and load/export logic
- `marketing_data.xlsx` - Exported sample marketing dataset
- `requirements.txt` - Python dependencies
