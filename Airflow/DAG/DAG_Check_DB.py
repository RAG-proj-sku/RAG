from airflow import DAG
from airflow.operators.dummy_operator import DummyOperator
from airflow.operators.python_operator import PythonOperator
import psycopg2
from datetime import datetime
import csv
import os

check_festival_db_dag = {
    'owner': 'skurag',
    'start_date': datetime(2024, 5, 14),
    'catchup': False,
    'schedule_interval': None
}

dag = DAG('Check_Festival_DB', default_args=check_festival_db_dag)

def select_from_festival():
    conn = psycopg2.connect(
        dbname="airflow",
        user="airflow",
        password="airflow",
        host="postgres",
        port="5432"
    )
    cur = conn.cursor()
    cur.execute("SELECT * FROM Festival;")
    rows = cur.fetchall()
    temp_dir = "/opt/airflow/temp/DB_csv"
    os.makedirs(temp_dir, exist_ok=True)
    file_name = f"Festival_DB_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.csv"
    file_path = os.path.join(temp_dir, file_name)
    with open(file_path, "w", newline="",encoding='cp949') as file:
        csv_writer = csv.writer(file)
        csv_writer.writerow([desc[0] for desc in cur.description])
        csv_writer.writerows(rows)
    cur.close()
    conn.close()

Create_select_all_csv_task = PythonOperator(
    task_id='Select_All_from_Festival',
    python_callable=select_from_festival,
    dag=dag
)

end_task = DummyOperator(task_id="end",dag = dag)

Create_select_all_csv_task >>end_task
