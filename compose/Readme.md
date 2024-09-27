# Airflow
## Instalacion
```
curl -LfO 'https://airflow.apache.org/docs/apache-airflow/2.8.2/docker-compose.yaml'
#modificado para no init
echo -e "AIRFLOW_UID=$(id -u)" > .env
docker compose up airflow-init

curl -LfO 'https://airflow.apache.org/docs/apache-airflow/2.8.2/airflow.sh'
chmod +x airflow.sh
./airflow.sh info
```

## Clean
```
docker compose down --volumes --remove-orphan
```

## Extra Worker

