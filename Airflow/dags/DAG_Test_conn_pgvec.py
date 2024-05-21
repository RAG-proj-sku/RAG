from airflow.models import DAG
from airflow.decorators import dag, task
from datetime import datetime

from airflow.operators.dummy_operator import DummyOperator
from airflow.providers.pgvector.hooks.pgvector import PgVectorHook

PGVECTOR_CONN_ID = "pgvector_default"

@dag(
    schedule_interval="@daily",
    start_date=datetime(2024, 5, 1),
    catchup=False
)
def Test_conn_pgvec():
    start = DummyOperator(task_id="start")

    @task
    def conn_pgvec_and_print(conn_id):
        hook = PgVectorHook(postgres_conn_id=conn_id)
        if hook.get_conn():
            print("Connected.")
        else:
            print("Error")

    conn_pgvec = conn_pgvec_and_print(PGVECTOR_CONN_ID)

    start >> conn_pgvec

dag_instance = Test_conn_pgvec()