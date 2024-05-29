from airflow.models import DAG
from airflow.decorators import dag, task
from datetime import datetime
import os
import csv
import json

from airflow.operators.bash_operator import BashOperator
from airflow.operators.python_operator import PythonOperator
from airflow.providers.pgvector.hooks.pgvector import PgVectorHook

PGVECTOR_CONN_ID = "pgvector_default"

@dag(
    dag_id="ETL_pgvec",
    schedule_interval="@daily",
    start_date=datetime(2024, 5, 21),
    catchup=False
)
def ETL_pgvec():
    # @task.bash(task_id="download_csv")
    # def download_csv() -> str:
    #     return "curl -o /opt/airflow/temp/Festival.csv https://www.data.go.kr/download/15013104/standard.do?dataType=csv"
    # download_csv_task = download_csv()

    @task(task_id="get_file_name_and_url")
    def read_json():
        with open('/opt/airflow/temp/json_data/File_Url.json',"r") as file:
            data = json.load(file)
        return data

    @task(task_id="download_csv_task",depends_on_past=True)
    def download_csv_task(task_instance):
        from ETL.download import download_csv
        # If we use more than 2 category, use iter.
        # Now we have one category. 'festival'
        json_data = task_instance.xcom_pull(task_ids='get_file_name_and_url')['festival']
        download_csv(json_data['file_name'], json_data['url'])

    @task(task_id="Transform",depends_on_past=True)
    def Transform(task_instance):
        Fest_file = "/opt/airflow/temp/"+task_instance.xcom_pull(task_ids='get_file_name_and_url')['festival']['file_name']
        with open('/opt/airflow/temp/json_data/Need_column.json',"r") as file:
            want_remain = json.load(file)['festival']
        res = []

        with open(Fest_file, "r", newline="", encoding='cp949') as file:
            csvreader = csv.DictReader(file)
            for row in csvreader:
                if datetime.now().date() < datetime.strptime(row["축제종료일자"], "%Y-%m-%d").date():
                    new_row = {header: row[header] for header in want_remain if header in row}
                    if not new_row.get('소재지도로명주소') and '소재지지번주소' in row:
                        new_row['소재지도로명주소'] = row['소재지지번주소']
                    res.append(new_row)

        output = "/opt/airflow/temp/Festival_res.csv"
        with open(output, "w", newline="", encoding='cp949') as file:
            writer = csv.DictWriter(file, fieldnames=want_remain)
            writer.writeheader()
            writer.writerows(res)
        
        os.remove(Fest_file)
        return {"transfromed_file":output}

    @task(task_id="Test_conn")
    def conn_pgvec(conn_id):
        from pgvec.conn import conn
        conn_id = conn(conn_id)
        return {'conn_id':conn_id}

    @task(task_id="embedding_and_insert_into_pgvec", depends_on_past=True)
    def embedding_and_insert(task_instance):
        from langchain_openai import OpenAIEmbeddings, ChatOpenAI
        #docker-compose.yml에 env확인

        def get_embedding(text):
            # openai_api_key = os.environ.get("OPENAI_API_KEY")
            embeddings = OpenAIEmbeddings(model="text-embedding-3-small",dimensions="512")
            response = embeddings.embed_query(text)
            return response
        
        def get_cord(location):
            from langchain_core.prompts import PromptTemplate
            import os
            llm = ChatOpenAI(model=os.environ.get("Model_name"))
            template = """
            Please provide the latitude and longitude for a given location.
            Format only latitude, longitude. Not any message.
            location = {location}
            """
            formatted_prompt = PromptTemplate(template=template, input_variables=["location"]).format(location=location)
            str = llm.invoke(formatted_prompt).content.split(",")
            return [str[0].strip(), str[1].strip()]

        file_path =  task_instance.xcom_pull(task_ids='Transform')['transfromed_file']

        hook = PgVectorHook(postgres_conn_id=task_instance.xcom_pull(task_ids='Test_conn')['conn_id'])
        conn = hook.get_conn()
        cursor = conn.cursor()

        with open('/opt/airflow/temp/json_data/SQL_String.json',"r") as file:
            sql_data = json.load(file)['festival']
        # this sql_data also need task to check exist json file.

        create_table_query=sql_data['create_table']
        cursor.execute(create_table_query)
        conn.commit()

        added_count = 0
        rows_to_insert = []
        with open(file_path, "r", encoding='cp949') as file:
            csvreader = csv.DictReader(file)
            for row in csvreader:
                festival_name = row["축제명"]
                festival_start_date = row["축제시작일자"]
                cursor.execute(sql_data['check_query'], (festival_name, festival_start_date))
                if cursor.fetchone()[0] == 0:
                    # When check duplicates query return 0, do embed.
                    name_vector = get_embedding(row["축제명"])
                    description_vector = get_embedding(row["축제내용"])
                    venue_vector = get_embedding(row["개최장소"])
                    #The cord(latitude, longitude) are blank, get cord with gpt
                    if row["위도"]=="":
                        cord = get_cord(row["소재지도로명주소"])
                        row["위도"] = cord[0]
                        row["경도"] = cord[1]
                    rows_to_insert.append(eval(sql_data['insert_row']))
                    added_count += 1

                    if added_count % 10 == 0:
                        insert_query = sql_data['insert_query']
                        cursor.executemany(insert_query, rows_to_insert)
                        print(insert_query,rows_to_insert)
                        conn.commit()
                        rows_to_insert = []
            if rows_to_insert:
                insert_query = sql_data['insert_query']
                cursor.executemany(insert_query, rows_to_insert)
                conn.commit()
        cursor.close()
        conn.close()
        os.remove(file_path)

        print(f"Added {added_count} new records to the database.")
    # All tasks have no parameter, so use function_name.
    # If we use variable data in json, we should make some tasks.

    Conn_pgvec_task = conn_pgvec(conn_id=PGVECTOR_CONN_ID)
    #embedding_and_insert_task = embedding_and_insert(conn_id = PGVECTOR_CONN_ID)

    read_json() >> download_csv_task() >> Transform() >> Conn_pgvec_task >> embedding_and_insert()

dag_instance = ETL_pgvec()