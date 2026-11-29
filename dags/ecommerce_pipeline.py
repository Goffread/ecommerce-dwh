from datetime import datetime
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

with DAG(dag_id="ecommerce_pipeline", schedule="@daily",
         start_date=datetime(2026, 11, 29), catchup=False) as dag:
    load_raw = BashOperator(task_id="load_raw", bash_command = "cd /opt/airflow && python -m etl.db_loader")
    dbt_build = BashOperator(task_id="dbt_build", bash_command = "cd /opt/airflow && /home/airflow/dbt-venv/bin/dbt build --project-dir dbt --profiles-dir dbt")
    load_raw >> dbt_build
