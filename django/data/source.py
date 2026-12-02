"""
Single source of truth — aligned with the HTML dashboard's numbers.
When KoboToolbox is connected, replace the data literals with API calls;
the column names stay the same.
"""
import pandas as pd


def load_participants() -> pd.DataFrame:
    """
    Pre-aggregated participant counts by type, gender, age, sector, programme.
    Column `count` is the number of participants in that cell.
    """
    data = [
        # ── FSCs (320 total: 160 M, 160 F) ──
        # by sector
        {"type":"FSC","gender":"Male",  "age_group":"","sector":"Gitoki",  "programme":"","occupation":"","value_chain":"","metric":"by_sector","count":92},
        {"type":"FSC","gender":"Female","age_group":"","sector":"Gitoki",  "programme":"","occupation":"","value_chain":"","metric":"by_sector","count":93},
        {"type":"FSC","gender":"Male",  "age_group":"","sector":"Kabarore","programme":"","occupation":"","value_chain":"","metric":"by_sector","count":68},
        {"type":"FSC","gender":"Female","age_group":"","sector":"Kabarore","programme":"","occupation":"","value_chain":"","metric":"by_sector","count":67},
        # by age group
        {"type":"FSC","gender":"","age_group":"18-25","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":42},
        {"type":"FSC","gender":"","age_group":"26-35","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":88},
        {"type":"FSC","gender":"","age_group":"36-45","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":102},
        {"type":"FSC","gender":"","age_group":"46-55","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":62},
        {"type":"FSC","gender":"","age_group":"56+",  "sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":26},
        # by occupation
        {"type":"FSC","gender":"","age_group":"","sector":"","programme":"","occupation":"Smallholder Farmer","value_chain":"","metric":"by_occupation","count":142},
        {"type":"FSC","gender":"","age_group":"","sector":"","programme":"","occupation":"Livestock Keeper",  "value_chain":"","metric":"by_occupation","count":86},
        {"type":"FSC","gender":"","age_group":"","sector":"","programme":"","occupation":"Agro-dealer",       "value_chain":"","metric":"by_occupation","count":54},
        {"type":"FSC","gender":"","age_group":"","sector":"","programme":"","occupation":"Agri-technician",  "value_chain":"","metric":"by_occupation","count":26},
        {"type":"FSC","gender":"","age_group":"","sector":"","programme":"","occupation":"Other",            "value_chain":"","metric":"by_occupation","count":12},

        # ── Livelihood Participants (198 total: 102 M, 96 F) ──
        {"type":"LP","gender":"Male",  "age_group":"","sector":"Gitoki",  "programme":"","occupation":"","value_chain":"","metric":"by_sector","count":58},
        {"type":"LP","gender":"Female","age_group":"","sector":"Gitoki",  "programme":"","occupation":"","value_chain":"","metric":"by_sector","count":54},
        {"type":"LP","gender":"Male",  "age_group":"","sector":"Kabarore","programme":"","occupation":"","value_chain":"","metric":"by_sector","count":44},
        {"type":"LP","gender":"Female","age_group":"","sector":"Kabarore","programme":"","occupation":"","value_chain":"","metric":"by_sector","count":42},
        {"type":"LP","gender":"","age_group":"18-25","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":32},
        {"type":"LP","gender":"","age_group":"26-35","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":58},
        {"type":"LP","gender":"","age_group":"36-45","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":64},
        {"type":"LP","gender":"","age_group":"46-55","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":34},
        {"type":"LP","gender":"","age_group":"56+",  "sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":10},
        {"type":"LP","gender":"","age_group":"","sector":"","programme":"","occupation":"Smallholder Farmer","value_chain":"","metric":"by_occupation","count":92},
        {"type":"LP","gender":"","age_group":"","sector":"","programme":"","occupation":"Livestock Keeper",  "value_chain":"","metric":"by_occupation","count":58},
        {"type":"LP","gender":"","age_group":"","sector":"","programme":"","occupation":"Agro-dealer",       "value_chain":"","metric":"by_occupation","count":28},
        {"type":"LP","gender":"","age_group":"","sector":"","programme":"","occupation":"Other",            "value_chain":"","metric":"by_occupation","count":20},
        # by value chain
        {"type":"LP","gender":"","age_group":"","sector":"","programme":"","occupation":"","value_chain":"Beans", "metric":"by_value_chain","count":68},
        {"type":"LP","gender":"","age_group":"","sector":"","programme":"","occupation":"","value_chain":"Chili", "metric":"by_value_chain","count":52},
        {"type":"LP","gender":"","age_group":"","sector":"","programme":"","occupation":"","value_chain":"Coffee","metric":"by_value_chain","count":45},
        {"type":"LP","gender":"","age_group":"","sector":"","programme":"","occupation":"","value_chain":"Maize", "metric":"by_value_chain","count":33},

        # ── Indirect Participants (1,240 total: 632 M, 608 F) ──
        {"type":"Indirect","gender":"","age_group":"0-17", "sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":210},
        {"type":"Indirect","gender":"","age_group":"18-25","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":380},
        {"type":"Indirect","gender":"","age_group":"26-35","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":420},
        {"type":"Indirect","gender":"","age_group":"36-45","sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":170},
        {"type":"Indirect","gender":"","age_group":"46+",  "sector":"","programme":"","occupation":"","value_chain":"","metric":"by_age","count":60},
        {"type":"Indirect","gender":"Male",  "age_group":"","sector":"Gitoki",  "programme":"","occupation":"","value_chain":"","metric":"by_sector","count":368},
        {"type":"Indirect","gender":"Female","age_group":"","sector":"Gitoki",  "programme":"","occupation":"","value_chain":"","metric":"by_sector","count":352},
        {"type":"Indirect","gender":"Male",  "age_group":"","sector":"Kabarore","programme":"","occupation":"","value_chain":"","metric":"by_sector","count":264},
        {"type":"Indirect","gender":"Female","age_group":"","sector":"Kabarore","programme":"","occupation":"","value_chain":"","metric":"by_sector","count":256},
    ]
    return pd.DataFrame(data)


def load_performance_fsc() -> pd.DataFrame:
    data = [
        {"activity":"Training","topic":"Skills Dev.",    "gender":"Male",  "count":17},
        {"activity":"Training","topic":"Skills Dev.",    "gender":"Female","count":15},
        {"activity":"Training","topic":"Vocational",     "gender":"Male",  "count": 9},
        {"activity":"Training","topic":"Vocational",     "gender":"Female","count": 7},
        {"activity":"Training","topic":"Business Plans", "gender":"Male",  "count":15},
        {"activity":"Training","topic":"Business Plans", "gender":"Female","count":13},
        {"activity":"Loan","topic":"Revolving Loans","gender":"Male",  "count":34},
        {"activity":"Loan","topic":"Revolving Loans","gender":"Female","count":30},
        {"activity":"Loan","topic":"Grants",         "gender":"Male",  "count":12},
        {"activity":"Loan","topic":"Grants",         "gender":"Female","count":10},
        {"activity":"Market","topic":"Market Linkages","gender":"Male",  "count":20},
        {"activity":"Market","topic":"Market Linkages","gender":"Female","count":16},
        {"activity":"PHM","topic":"PHM",             "gender":"Male",  "count":44},
        {"activity":"PHM","topic":"PHM",             "gender":"Female","count":42},
        {"activity":"Training","topic":"GAP",        "gender":"Male",  "count":64},
        {"activity":"Training","topic":"GAP",        "gender":"Female","count":60},
        {"activity":"Training","topic":"CSA",        "gender":"Male",  "count":50},
        {"activity":"Training","topic":"CSA",        "gender":"Female","count":48},
    ]
    return pd.DataFrame(data)


def load_performance_lp() -> pd.DataFrame:
    data = [
        {"activity":"Training","topic":"Skills Dev.",    "gender":"Male",  "count":10},
        {"activity":"Training","topic":"Skills Dev.",    "gender":"Female","count": 8},
        {"activity":"Training","topic":"Vocational",     "gender":"Male",  "count": 6},
        {"activity":"Training","topic":"Vocational",     "gender":"Female","count": 6},
        {"activity":"Training","topic":"Business Plans", "gender":"Male",  "count": 5},
        {"activity":"Training","topic":"Business Plans", "gender":"Female","count": 5},
        {"activity":"Loan","topic":"Revolving Loans","gender":"Male",  "count":26},
        {"activity":"Loan","topic":"Revolving Loans","gender":"Female","count":22},
        {"activity":"Loan","topic":"Grants",         "gender":"Male",  "count":10},
        {"activity":"Loan","topic":"Grants",         "gender":"Female","count": 8},
        {"activity":"Market","topic":"Market Linkages","gender":"Male",  "count":10},
        {"activity":"Market","topic":"Market Linkages","gender":"Female","count": 8},
        {"activity":"Training","topic":"PHM",        "gender":"Male",  "count":22},
        {"activity":"Training","topic":"PHM",        "gender":"Female","count":20},
        {"activity":"Training","topic":"GAP",        "gender":"Male",  "count":30},
        {"activity":"Training","topic":"GAP",        "gender":"Female","count":26},
        {"activity":"Training","topic":"CSA",        "gender":"Male",  "count":20},
        {"activity":"Training","topic":"CSA",        "gender":"Female","count":18},
    ]
    return pd.DataFrame(data)


def load_finance() -> pd.DataFrame:
    data = [
        {"type":"FSC","channel":"Revolving Loans","amount_rwf":22_400_000,"status":"On Track"},
        {"type":"FSC","channel":"Grants",         "amount_rwf": 8_200_000,"status":"On Track"},
        {"type":"LP", "channel":"Revolving Loans","amount_rwf":18_600_000,"status":"On Track"},
        {"type":"LP", "channel":"Grants",         "amount_rwf": 4_600_000,"status":"Late"},
        {"type":"Repayment","channel":"On Track", "amount_rwf":92,"status":""},
        {"type":"Repayment","channel":"Late",     "amount_rwf":14,"status":""},
        {"type":"Repayment","channel":"Defaulted","amount_rwf": 6,"status":""},
    ]
    return pd.DataFrame(data)


def load_market() -> pd.DataFrame:
    data = [
        {"commodity":"Beans", "revenue_rwf":12_400_000,"contracts":7,"gender":"Male",  "male_rev":6_800_000,"female_rev":5_600_000},
        {"commodity":"Coffee","revenue_rwf": 9_800_000,"contracts":5,"gender":"Male",  "male_rev":5_200_000,"female_rev":4_600_000},
        {"commodity":"Chili", "revenue_rwf": 7_200_000,"contracts":4,"gender":"Male",  "male_rev":3_800_000,"female_rev":3_400_000},
        {"commodity":"Maize", "revenue_rwf": 5_100_000,"contracts":2,"gender":"Male",  "male_rev":2_700_000,"female_rev":2_400_000},
    ]
    return pd.DataFrame(data)


def load_phm() -> pd.DataFrame:
    data = [
        {"material":"Storage Bags",      "total":80,"male":42,"female":38},
        {"material":"Moisture Meters",   "total":24,"male":12,"female":12},
        {"material":"Threshing Machines","total":12,"male": 7,"female": 5},
        {"material":"Packaging Materials","total":94,"male":48,"female":46},
    ]
    return pd.DataFrame(data)


def load_business_growth() -> pd.DataFrame:
    data = [
        {"month":"Jan","male_income_krw":36,"female_income_krw":32},
        {"month":"Feb","male_income_krw":38,"female_income_krw":34},
        {"month":"Mar","male_income_krw":42,"female_income_krw":36},
        {"month":"Apr","male_income_krw":46,"female_income_krw":39},
    ]
    return pd.DataFrame(data)


def load_green_jobs() -> pd.DataFrame:
    data = [
        {"job_type":"Full-time",  "male":168,"female":152,"avg_wage_rwf":120_000,"security":"Permanent"},
        {"job_type":"Part-time",  "male":120,"female":120,"avg_wage_rwf": 65_000,"security":"Temporary"},
        {"job_type":"Contractual","male":142,"female":140,"avg_wage_rwf": 45_000,"security":"Temporary"},
        {"job_type":"Casual",     "male": 52,"female": 50,"avg_wage_rwf": 25_000,"security":"Seasonal"},
    ]
    return pd.DataFrame(data)


def load_service_delivery() -> pd.DataFrame:
    data = [
        {"service":"Vaccination",             "male":350,"female":330,"sector":"Gitoki"},
        {"service":"Artificial Insemination", "male":220,"female":200,"sector":"Kabarore"},
        {"service":"Advisory Services",       "male":290,"female":270,"sector":"Gitoki"},
        {"service":"Input Distribution",      "male":260,"female":230,"sector":"Kabarore"},
    ]
    return pd.DataFrame(data)

def load_employers() -> pd.DataFrame:
    """Placeholder data for employer linkages."""
    data = [
        {"employer_name": "Rwanda Grains Co.", "sector": "Gitoki", "participants_placed": 45, "gender": "Male", "avg_wage_rwf": 85000, "contract_status": "Signed"},
        {"employer_name": "Rwanda Grains Co.", "sector": "Gitoki", "participants_placed": 30, "gender": "Female", "avg_wage_rwf": 85000, "contract_status": "Signed"},
        {"employer_name": "Kigali Fresh Market", "sector": "Kabarore", "participants_placed": 25, "gender": "Male", "avg_wage_rwf": 95000, "contract_status": "Signed"},
        {"employer_name": "Kigali Fresh Market", "sector": "Kabarore", "participants_placed": 20, "gender": "Female", "avg_wage_rwf": 95000, "contract_status": "Pending"},
        {"employer_name": "East Africa Coffee", "sector": "Gitoki", "participants_placed": 15, "gender": "Male", "avg_wage_rwf": 110000, "contract_status": "Signed"},
        {"employer_name": "East Africa Coffee", "sector": "Gitoki", "participants_placed": 10, "gender": "Female", "avg_wage_rwf": 110000, "contract_status": "Signed"},
        {"employer_name": "AgroLink Ltd.", "sector": "Kabarore", "participants_placed": 12, "gender": "Female", "avg_wage_rwf": 75000, "contract_status": "Signed"},
        {"employer_name": "AgroLink Ltd.", "sector": "Kabarore", "participants_placed": 8, "gender": "Male", "avg_wage_rwf": 75000, "contract_status": "Pending"},
        {"employer_name": "Hillside Farms", "sector": "Gitoki", "participants_placed": 35, "gender": "Male", "avg_wage_rwf": 70000, "contract_status": "Signed"},
        {"employer_name": "Hillside Farms", "sector": "Gitoki", "participants_placed": 22, "gender": "Female", "avg_wage_rwf": 70000, "contract_status": "Signed"},
    ]
    return pd.DataFrame(data)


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
