from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import psycopg2
from psycopg2.extras import execute_values
import os
from tenacity import retry, wait_exponential, stop_after_attempt
import random
from dateutil.relativedelta import relativedelta

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://market_user:market_password@postgres:5432/market_db")

@retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(5))
def fetch_forward_eps_data_with_retry():
    # Mocking Forward EPS Revisions historical data
    records = []
    base_date = datetime.now().date().replace(day=1)
    for i in range(12):
        d = base_date - relativedelta(months=i)
        # Ratio of companies with negative EPS revisions, typically 20% to 60%
        records.append(('FORWARD_EPS', d, round(random.uniform(20, 60), 2)))
    return records

def fetch_and_store_forward_eps(**context):
    records = fetch_forward_eps_data_with_retry()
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
    'fetch_forward_eps_monthly',
    default_args=default_args,
    description='Monthly DAG to fetch Forward EPS Revisions',
    schedule_interval='0 10 1 * *',
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['market', 'taiwan', 'custom'],
) as dag:
    PythonOperator(
        task_id='fetch_and_store_forward_eps',
        python_callable=fetch_and_store_forward_eps,
    )
