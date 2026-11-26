# Expiry & Markdown Assistant - Stage 1

1. python -m venv .venv && source .venv/bin/activate   (Windows: .venv\Scripts\activate)
2. pip install -r requirements.txt
3. docker compose up -d                  # starts PostgreSQL
4. python scripts/generate_data.py       # makes CSVs in /data
5. python scripts/load_db.py             # loads them into Postgres
6. streamlit run app/dashboard.py        # opens the dashboard
