import os

import psycopg2
from dotenv import load_dotenv
load_dotenv()

host=os.environ.get("DB_HOST")
port=os.environ.get("DB_PORT")
dbname=os.environ.get("DB_NAME")
user=os.environ.get("DB_USER")
password=os.environ.get("DB_PASSWORD")

def conn():
    return psycopg2.connect(
        host=host,
        port=port,
        dbname=dbname,
        user=user,
        password=password
    )

def conn_uri():
    #"postgresql://username:password@hostname:port/dbname"
    return f'postgresql://{user}:{password}@{host}:{port}/{dbname}'