import subprocess
from datetime import datetime
import os
from dotenv import load_dotenv
load_dotenv()

def backup(list):
    subprocess.run(["mkdir", "-p", "temp/DB/pgvec"])
    # command = f'PGPASSWORD={os.environ.get("PGVECTOR_PASSWORD")} pg_dump -h {list['host']} -U {list['user']} -d {list['database']} -t festival_embeddings -f /opt/airflow/temp/DB/pgvec/Festival_embeddings_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.sql'
    # process = subprocess.run(command, shell=True, check=True, stdout=subprocess.DEVNULL, text=True)
    command = [
        f'PGPASSWORD={os.environ.get("PGVECTOR_PASSWORD")}',
        "pg_dump",
        "-h", list['host'],
        "-U", list['user'],
        "-d", list['database'],
        "-t", "festival_embeddings",
        ">", f"/opt/airflow/temp/DB/pgvec/Festival_embeddings_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.sql",
    ]
    # list format didnt work. 
    # shell을 사용하니까 정상작동하는데..
    # 테이블의 이름도 xcom으로 할 수는 있음.
    process = subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, text=True)