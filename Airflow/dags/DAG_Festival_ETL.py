from airflow import DAG
from airflow.operators.dummy_operator import DummyOperator
from airflow.operators.bash_operator import BashOperator
from airflow.operators.python_operator import PythonOperator
import psycopg2
import os
import csv
from datetime import datetime

festival_dag = {
    'owner': 'skurag',
    'depends_on_past': True,
    'start_date': datetime(2024, 5, 14),
    'catchup': False,
    'retries': 1,
}

dag = DAG('SKU_RAG_FESTIVAL',
          default_args=festival_dag,
          description='ETL the festival data into DB',
          schedule_interval='@daily',
          catchup=False)

start_task = DummyOperator(task_id='start', dag=dag)

download_csv = BashOperator(
    task_id="download_csv",
    bash_command = "curl -o /opt/airflow/temp/Festival.csv https://www.data.go.kr/download/15013104/standard.do?dataType=csv",
    dag = dag)

def Transform():
    Fest_file = "/opt/airflow/temp/Festival.csv"
    want_remain = ["축제명", "개최장소", "축제시작일자", "축제종료일자", "축제내용", "전화번호", "관련정보", "소재지도로명주소"]
    res = []

    with open(Fest_file, "r", newline="",encoding='cp949') as file:
        csvreader = csv.DictReader(file)
        for row in csvreader:
            new_row = {header: row[header] for header in want_remain if header in row}
            res.append(new_row)

    output_file = "/opt/airflow/temp/Festival_res.csv"
    with open(output_file, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=want_remain)
        writer.writeheader()
        writer.writerows(res)
    
    os.remove(Fest_file)

transform_task = PythonOperator(task_id="transfrom_csv",python_callable=Transform, dag=dag)

def Load():
    file_path = "/opt/airflow/temp/Festival_res.csv"
    conn = psycopg2.connect(
        dbname="airflow",
        user="airflow",
        password="airflow",
        host="postgres",
        port="5432"
    )
    cur = conn.cursor()
    create_table_query ="""
            CREATE TABLE IF NOT EXISTS Festival (
            축제명 TEXT NOT NULL,
            개최장소 TEXT NOT NULL,
            축제시작일자 DATE NOT NULL,
            축제종료일자 DATE NOT NULL,
            축제내용 TEXT NOT NULL,
            전화번호 TEXT,
            관련정보 TEXT,
            소재지도로명주소 TEXT NOT NULL,
            PRIMARY KEY (축제명, 축제시작일자)
        );
        """
    cur.execute(create_table_query)

    with open(file_path,"r") as file:
        csvreader = csv.DictReader(file)
        for row in csvreader:
            insert_query = """
                        INSERT INTO Festival (축제명, 개최장소, 축제시작일자, 축제종료일자, 축제내용, 전화번호, 관련정보, 소재지도로명주소)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (축제명, 축제시작일자) DO NOTHING;
                    """
            data = (
                row['축제명'], row['개최장소'], row['축제시작일자'], row['축제종료일자'],
                row['축제내용'], row['전화번호'], row['관련정보'], row['소재지도로명주소']
            )
            cur.execute(insert_query, data)
        conn.commit()
    cur.close()
    conn.close()

    os.remove(file_path)
load_task = PythonOperator(task_id="load_data_into_DB",python_callable=Load, dag=dag)

end_task = DummyOperator(task_id="end", dag=dag)

start_task >> download_csv >> transform_task >> load_task >> end_task
