# Running Airflow on docker.

### Create project-folder and move to Folder.
Download or Move docker-compose.yaml to folder.

You can download official compose.yml
'''md
* curl -LfO 'https://airflow.apache.org/docs/apache-airflow/2.9.1/docker-compose.yaml'
'''
and add temp folder.
'''md
x-airflow-common:
  volumes:
    - ${AIRFLOW_PROJ_DIR:-.}/temp:/opt/airflow/temp
'''

In the Project-folder, creates some directories in folder.
These folder will share data between local and container.
'''md
mkdir -p ./dags ./logs ./plugins ./config ./temp
echo -e "AIRFLOW_UID=$(id -u)" > .env
'''

If you dont create folders, folders will root user ownership.
And need to create .env for uid. It will notice your uid and get permisson.


# Start Airflow
First time you should airflow init, for database migrations and create the first user account.
'''md
docker-compose up airflow-init
'''

After you init airflow, you can run airflow with
'''md
docker-compose up
'''

