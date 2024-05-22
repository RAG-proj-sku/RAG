from airflow import DAG
from airflow.decorators import dag, task
from datetime import datetime

from airflow.operators.python_operator import PythonOperator
from airflow.providers.pgvector.hooks.pgvector import PgVectorHook

PGVECTOR_CONN_ID = "pgvector_default"

@dag(
    dag_id="backup_pgvec",
    schedule_interval="@daily",
    start_date=datetime(2024, 5, 21),
    catchup=False
)
def Out_Pgvec_to_csv():
    @task(task_id="Test_conn")
    def conn_pgvec(conn_id):
        from pgvec.conn import conn
        conn_id = conn(conn_id)
        return {'conn_id':conn_id}

    @task(task_id="push_pgvec_value_to_Xcom", depends_on_past=True)
    def send_conn_value(task_instance):
        hook = PgVectorHook(postgres_conn_id=task_instance.xcom_pull(task_ids='Test_conn')['conn_id'])
        conn = hook.get_conn()
        return {'host':conn.get_dsn_parameters()['host'], 'user':conn.get_dsn_parameters()['user'], 'database':conn.get_dsn_parameters()['dbname']}
    
    @task(task_id="backup")
    def out(task_instance):
        from pgvec.backup import backup
        backup(task_instance.xcom_pull(task_ids='push_pgvec_value_to_Xcom'))

    Conn_pgvec_task = conn_pgvec(conn_id=PGVECTOR_CONN_ID)
    Conn_pgvec_task >> send_conn_value() >> out()
    
dag_instance = Out_Pgvec_to_csv()