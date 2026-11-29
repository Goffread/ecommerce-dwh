FROM apache/airflow:3.3.2
COPY requirements.txt requirements-dbt.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements.txt
RUN python -m venv /home/airflow/dbt-venv
RUN /home/airflow/dbt-venv/bin/pip install -r /tmp/requirements-dbt.txt