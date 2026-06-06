from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import requests
import psycopg2
from psycopg2.extras import execute_values
from tenacity import retry, wait_exponential, stop_after_attempt
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://market_user:market_password@postgres:5432/market_db")
FRED_API_KEY = os.getenv("FRED_API_KEY", "dummy_key")

@retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(5))
def fetch_fred_data_with_retry(series_id: str):
    # FRED API endpoint
    url = f"https://api.stlouisfed.org/fred/series/observations?series_id={series_id}&api_key={FRED_API_KEY}&file_type=json"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()

def fetch_and_store_fred(**context):
    try:
        # BAMLH0A0HYM2 is ICE BofA US High Yield Index Option-Adjusted Spread
        data = fetch_fred_data_with_retry("BAMLH0A0HYM2")
        observations = data.get('observations', [])
        
        if not observations:
            print("No data fetched from FRED.")
            return

        records = []
        for obs in observations[-5:]: # Last 5 records
            if obs['value'] != '.':
                records.append(('HY_SPREAD', obs['date'], float(obs['value'])))

        if not records:
            return

        # Store in PostgreSQL with UPSERT
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        insert_query = """
            INSERT INTO indicator_data (indicator_id, date, value)
            VALUES %s
            ON CONFLICT (indicator_id, date) 
            DO UPDATE SET 
                value = EXCLUDED.value,
                updated_at = CURRENT_TIMESTAMP;
        """
        
        execute_values(cur, insert_query, records)
        conn.commit()
        print(f"Successfully inserted/updated {len(records)} records for FRED High-Yield Bond Spread.")
        
    except Exception as e:
        print(f"Error fetching/updating FRED data: {e}")
        if 'conn' in locals() and conn:
            conn.rollback()
        raise e
    finally:
        if 'cur' in locals() and cur:
            cur.close()
        if 'conn' in locals() and conn:
            conn.close()

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'fetch_fred_daily',
    default_args=default_args,
    description='Daily DAG to fetch FRED data with robust retry',
    schedule_interval='0 12 * * *', # Run daily
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['market', 'us', 'macro'],
) as dag:

    fetch_task = PythonOperator(
        task_id='fetch_and_store_fred',
        python_callable=fetch_and_store_fred,
    )
