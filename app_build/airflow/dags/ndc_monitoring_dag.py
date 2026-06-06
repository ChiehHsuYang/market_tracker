from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import requests
import psycopg2
from psycopg2.extras import execute_values
import os
from tenacity import retry, wait_exponential, stop_after_attempt
import json

# Use environment variable or default local dev URL
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://market_user:market_password@postgres:5432/market_db")

@retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(5))
def fetch_ndc_data_with_retry():
    # NDC Monitoring Indicator (景氣對策信號綜合判斷分數)
    # Using open data proxy/mock if direct API is complex
    # For now, we mock fetching since open data APIs require specific query params
    # In production, replace with real URL
    # response = requests.get('https://openapi.ndc.gov.tw/...')
    # response.raise_for_status()
    # return response.json()
    
    # Mocking real NDC historical data logic for now
    import random
    from dateutil.relativedelta import relativedelta
    records = []
    base_date = datetime.now().date().replace(day=1)
    for i in range(12):
        d = base_date - relativedelta(months=i)
        records.append(('MONITORING_INDICATOR', d, random.randint(9, 45)))
    return records

def fetch_and_store_monitoring(**context):
    records = fetch_ndc_data_with_retry()
    
    if not records:
        print("No data fetched from NDC.")
        return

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
        print(f"Successfully inserted/updated {len(records)} records for MONITORING_INDICATOR.")
        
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
    'fetch_ndc_monitoring_monthly',
    default_args=default_args,
    description='Monthly DAG to fetch NDC Monitoring Indicator',
    schedule_interval='0 10 1 * *', # Run at 10:00 AM UTC on the 1st of every month
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['market', 'taiwan', 'ndc'],
) as dag:

    fetch_task = PythonOperator(
        task_id='fetch_and_store_monitoring',
        python_callable=fetch_and_store_monitoring,
    )
