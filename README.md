# Ecommerce-dwh

A portfolio data warehouse project built on the Olist e-commerce dataset.
Output: star schema with 2 fact tables and 2 dimension tables. 
The pipeline is orchestrated by an Airflow DAG. 

## Architecture

CSV -> Python loader -> raw -> dbt staging -> dbt marts, Airflow.

## Tech stack

Python 3.13, PostgreSQL 16, dbt 1.11, Airflow 3.3, Docker Compose, Github  Actions, pytest

## Data model

- fct_order_items - one row per order_id + order_item_id
- fct_orders - one row per order_id
- dim_customers - one row per customer_id
- dim_products - one row per product_id

More detail: [Marts-design](docs/marts-design.md)

## Key design decisions

- idempotent loader (load journal with hash, one transaction per file)
- raw layer keeps all columns as text
- staging models deduplicate data
- numeric format for money data
- invalid source values become NULL (NULLIF) instead of deleting rows
- revenue = price + freight_value from order_items, delivered orders only

## How to run

1. Git clone and change directory
    ```bash
    git clone https://github.com/Goffread/ecommerce-dwh.git && cd ecommerce-dwh
    ```
2. Download zip file (9 files in, but we need just 5) from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce/data)

3. Rename 5 files as showed in [Data-files](docs/data-files.md). We use this 5 files:
- customers.csv
- orders.csv
- order_items.csv
- order_payments.csv
- products.csv

4. Move this CSV files to data/

5. Copy .env.example as .env and fill with your data
    ```bash
    cp .env.example .env
    ```

6. Containers run
    ```bash
    docker compose up -d --build
    ```

7. Create raw tables:
    ```bash
    docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < sql/01_raw_tables.sql
    ```

8. Airflow UI:
url: [Localhost 8081](http://localhost:8081), username: admin, password you can see in container's logs. 
    ```bash
    docker compose logs airflow | grep -i password
    ```

9. Run DAG:
Run ecommerce_pipeline with button Trigger. Expect load_raw -> dbt_build, in dbt_build logs line "Done. PASS=29"

10. Optional: without Airflow:
    ```bash
    python -m venv .venv
    source .venv/Scripts/activate # path for Windows
    .venv/bin/activate # path for Linux
    python -m pip install -r requirements.txt
    python -m pip install -r requirements-dbt.txt
    python -m pip install -r requirements-dev.txt
    python -m etl.db_loader
    python -m pytest -q
    set -a; source .env; set +a
    dbt build --project-dir dbt --profiles-dir dbt
    ```

## Testing & CI

- unit tests for pure functions in etl/hash_and_clean.py 
- CI on empty tables, checks SQL compilation and run pytest

## Limitations

- Airflow standalone on SQLite (not for production)
- Only 5 of 9 source files are loaded
- CI without dataset, on empty tables, thus checks only SQL compilation and run on real PostgreSQL
- No tests on source level
- Other data errors will be known only after run Airflow DAG dbt_build.

## Dataset & license

Olist, Kaggle, CC BY-NC-SA 4.0, [Kaggle/Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce/data)
