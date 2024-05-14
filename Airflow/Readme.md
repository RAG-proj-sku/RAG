# Running Airflow on docker.

## Create project-folder and move to Folder.
Download or Move docker-compose.yaml to folder.

You can download official compose.yml
```yaml
curl -LfO 'https://airflow.apache.org/docs/apache-airflow/2.9.1/docker-compose.yaml'
```

and add temp folder in volumes.
```yaml
x-airflow-common:
    volumes:
        - ${AIRFLOW_PROJ_DIR:-.}/temp:/opt/airflow/temp
```

In the Project-folder, creates some directories in folder.
These folder will share data between local and container.
```yaml
mkdir -p ./dags ./logs ./plugins ./config ./temp
echo -e "AIRFLOW_UID=$(id -u)" > .env
```

If you dont create folders, folders will root user ownership.
And need to create .env for uid. It will notice your uid and get permisson.

## Start Airflow
First time you should airflow init, for database migrations and create the first user account.
```yaml
docker-compose up airflow-init
```

After you init airflow, you can run airflow with
```yaml
docker-compose up
```

<br><br>
## 프로젝트 폴더를 만들고 해당 폴더로 이동.
docker-compose.yaml을 폴더로 다운로드.

공식 compose.yml은 다음과 같은 명령어로 다운 가능.
```yaml
* curl -LfO 'https://airflow.apache.org/docs/apache-airflow/2.9.1/docker-compose.yaml'
```

그후 temp를 volumes에 넣어준다.
```yaml
x-airflow-common:
    volumes:
        - ${AIRFLOW_PROJ_DIR:-.}/temp:/opt/airflow/temp
```

프로젝트 폴더에서, 몇개의 폴더를 만들어준다.
이 폴더들은 볼륨폴더들로 컨테이너와 로컬을 동기화 시켜준다.
```yaml
mkdir -p ./dags ./logs ./plugins ./config ./temp
echo -e "AIRFLOW_UID=$(id -u)" > .env
```

폴더를 생성하지 않고 실행하면 로컬에서 자동으로 만들어 주는데, 그러면 권한이 root로 되서 권한오류가 뜬다.
그리고 .env 파일에 UID를 선언해줌으로써, airflow를 실행 할 때 누가 실행하는지 알려줌으로 권한을 받는다.


## Airflow 시작
처음 실행할때 init으로 DB초기화를 해준다.
```yaml
docker-compose up airflow-init
```

한번 초기화를 하면, 다음에 실행할때는 up으로 실행이 가능하다.
```yaml
docker-compose up
```

