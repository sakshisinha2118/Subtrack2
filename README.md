# SubTrack

A lightweight subscription manager for tracking recurring costs, monthly budgets, and upcoming renewals. Built with Streamlit, SQLite, Pandas, and Matplotlib.

## Features

- View monthly and annual subscription spend at a glance
- Set a monthly budget and track what remains
- Browse spending by category
- Find upcoming renewals and update service details
- Keep subscription data in a local SQLite database

## Run locally

From this directory, install the dependencies and start the app:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The app creates `subtrack.db` next to the source files on first run. This database is intentionally excluded from Git so personal subscription records stay on your device.
