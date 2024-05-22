from airflow.providers.pgvector.hooks.pgvector import PgVectorHook

# def conn(conn_id):
#     hook = PgVectorHook(postgres_conn_id=conn_id)
#     try:
#         hook.get_conn()
#         return {"conn_id":conn_id}
#     except Exception as e:
#         print('pgvec_conn failed.')

def conn(conn_id):
    hook = PgVectorHook(postgres_conn_id=conn_id)
    try:
        hook.get_conn()
        return conn_id
    except Exception as e:
        print('pgvec_conn failed.')