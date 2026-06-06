from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import os
from tenacity import retry, wait_exponential, stop_after_attempt

# Use environment variable or default local dev URL
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://market_user:market_password@postgres:5432/market_db")

@retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(5))
def fetch_taiex_data_with_retry():
    # Fetch TAIEX data (^TWII) using yfinance with tenacity retry to prevent rate limit failures
    ticker = yf.Ticker("^TWII")
    hist = ticker.history(period="5d")
    return hist

def fetch_and_store_taiex(**context):
    hist = fetch_taiex_data_with_retry()
    
    if hist.empty:
        print("No data fetched from yfinance.")
        return

    # Drop any rows where 'Close' is NaN due to market holidays or data errors
    hist = hist.dropna(subset=['Close'])

    records = []
    for index, row in hist.iterrows():
        # index is a pandas Timestamp with timezone info
        date_val = index.date()
        value_val = float(row['Close'])
        records.append(('TAIEX', date_val, value_val))

    # Store in PostgreSQL with UPSERT
    try:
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
        print(f"Successfully inserted/updated {len(records)} records for TAIEX.")
        
    except Exception as e:
        print(f"Error updating database: {e}")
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
    'fetch_taiex_daily',
    default_args=default_args,
    description='Daily DAG to fetch TAIEX from yfinance',
    schedule_interval='0 16 * * 1-5', # Run at 16:00 UTC every weekday
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['market', 'taiwan'],
) as dag:

    fetch_task = PythonOperator(
        task_id='fetch_and_store_taiex',
        python_callable=fetch_and_store_taiex,
    )
