import pandas as pd
from database.db_setup import get_engine

# Create a single engine instance to reuse connections
engine = get_engine()

def _fetch_data(table_name: str) -> pd.DataFrame:
    """Helper function to fetch an entire table from PostgreSQL."""
    try:
        return pd.read_sql(f"SELECT * FROM {table_name}", engine)
    except Exception as e:
        print(f"Error loading {table_name}: {e}")
        return pd.DataFrame()

def load_participants(): return _fetch_data("participants")
def load_performance_fsc(): return _fetch_data("performance_fsc")
def load_performance_lp(): return _fetch_data("performance_lp")
def load_finance(): return _fetch_data("finance")
def load_market(): return _fetch_data("market")
def load_phm(): return _fetch_data("phm")
def load_business_growth(): return _fetch_data("business_growth")
def load_green_jobs(): return _fetch_data("green_jobs")
def load_service_delivery(): return _fetch_data("service_delivery")
def load_employers(): return _fetch_data("employers")

DATASET_REGISTRY = {
    "Project Participants": load_participants,
    "Performance (FSC)": load_performance_fsc,
    "Performance (Livelihood Participants)": load_performance_lp,
    "Access to Finance": load_finance,
    "Access to Market": load_market,
    "PHM": load_phm,
    "Business Growth": load_business_growth,
    "Green Jobs": load_green_jobs,
    "Service Delivery": load_service_delivery,
    "Linkage to Employers": load_employers,
}