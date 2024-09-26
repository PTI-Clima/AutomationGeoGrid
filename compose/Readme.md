# Airflow
> El usuario que ejecute esto necestia configurar la variable LCSC_EMAIL_PASS en el entorno antes de ejecutar docker compose
## Instalacion
```
curl -LfO 'https://airflow.apache.org/docs/apache-airflow/2.8.2/docker-compose.yaml'
#modificado para no init
echo -e "AIRFLOW_UID=$(id -u)" > .env
docker compose up airflow-init
docker compose --profile flower up -d 

curl -LfO 'https://airflow.apache.org/docs/apache-airflow/2.8.2/airflow.sh'
chmod +x airflow.sh
./airflow.sh info
```

## Clean
```
docker compose down --volumes --remove-orphan
```

## Extra Worker

