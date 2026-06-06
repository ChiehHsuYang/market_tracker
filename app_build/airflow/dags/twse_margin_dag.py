from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import psycopg2
from psycopg2.extras import execute_values
import os
from tenacity import retry, wait_exponential, stop_after_attempt
import random

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://market_user:market_password@postgres:5432/market_db")

@retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(5))
def fetch_twse_margin_data_with_retry():
    # Mocking TWSE Margin Maintenance Ratio historical data
    records = []
    base_date = datetime.now().date()
    for i in range(10):
        d = base_date - timedelta(days=i)
        if d.weekday() < 5: # Only weekdays
            # Ratio typically between 140% and 180%
            records.append(('MARGIN_RATIO', d, round(random.uniform(140, 180), 2)))
    return records

def fetch_and_store_margin(**context):
    records = fetch_twse_margin_data_with_retry()
    if not records:
        return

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
    except Exception as e:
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
    'fetch_twse_margin_daily',
    default_args=default_args,
    description='Daily DAG to fetch TWSE Margin Ratio',
    schedule_interval='0 18 * * 1-5',
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['market', 'taiwan', 'twse'],
) as dag:
    PythonOperator(
        task_id='fetch_and_store_margin',
        python_callable=fetch_and_store_margin,
    )
