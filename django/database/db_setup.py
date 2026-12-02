import pandas as pd
from sqlalchemy import create_engine, text
import urllib.parse
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# --- DATABASE CONFIGURATION ---
DB_USER = "postgres"
DB_PASSWORD = "123"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "crcsp_db"

encoded_password = urllib.parse.quote_plus(DB_PASSWORD)

def get_engine(db_name=DB_NAME):
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        # SQLAlchemy requires 'postgresql://' instead of 'postgres://'
        if database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql://", 1)
        return create_engine(database_url)
    
    # Fallback for local development
    return create_engine(f"postgresql+psycopg2://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{db_name}")
 
def create_database():
    default_engine = get_engine("postgres")
    with default_engine.connect() as conn:
        conn.execute(text("COMMIT"))
        try:
            conn.execute(text(f"CREATE DATABASE {DB_NAME}"))
            print(f"Database '{DB_NAME}' created successfully.")
        except Exception as e:
            print(f"Database '{DB_NAME}' already exists. Proceeding...")

def setup_tables():
    engine = get_engine()
    
    # NOW this import will work
    from data.source import (
        load_participants, load_performance_fsc, load_performance_lp,
        load_finance, load_market, load_phm, load_business_growth,
        load_green_jobs, load_service_delivery, load_employers
    )
    
    datasets = {
        "participants": load_participants(),
        "performance_fsc": load_performance_fsc(),
        "performance_lp": load_performance_lp(),
        "finance": load_finance(),
        "market": load_market(),
        "phm": load_phm(),
        "business_growth": load_business_growth(),
        "green_jobs": load_green_jobs(),
        "service_delivery": load_service_delivery(),
        "employers": load_employers()
    }
    
    for table_name, df in datasets.items():
        print(f"Uploading {table_name}...")
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"✅ Table '{table_name}' created with {len(df)} rows.")

if __name__ == "__main__":
    create_database()
    setup_tables()
