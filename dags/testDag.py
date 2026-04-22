from airflow import DAG
from datetime import datetime
from lcsc_common.test_helper import buildTestTask

with DAG(
    dag_id='test_r_script',
    schedule_interval=None,
    start_date=datetime(2024, 1, 1),
) as dag:

    run_r_script = buildTestTask(
        dag=dag,
        task_id='run_r_script',
        script='pruebas_bbdd.R',
    )
