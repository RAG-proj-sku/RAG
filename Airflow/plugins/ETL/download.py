import subprocess

def download_csv(file_name, url):
    command = f'curl -o /opt/airflow/temp/{file_name} {url}'
    process = subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, text=True)