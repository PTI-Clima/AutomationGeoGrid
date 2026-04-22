from docker.types import Mount
import os
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.utils.trigger_rule import TriggerRule

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')

test_mounts = [
    Mount(source=REPO_FILES+"/dags", target="/opt/airflow/dags", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/logs", target="/opt/airflow/logs", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/config", target="/opt/airflow/config", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/plugins", target="/opt/airflow/plugins", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs", target="/opt/airflow/libs", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/data_raw", target="/media/data/geogrid/data_raw", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/data", target="/media/data/geogrid/data", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/out", target="/media/data/geogrid/out", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow_rt", target="/media/data/geogrid/data_flow", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow_rt/R", target="/media/data/geogrid/R", type="bind"),
    Mount(source="/tmp", target="/tmp", type="bind"),
    Mount(source="/home/mgil/pruebas", target="/home/mgil/pruebas", type="bind"),
]

def buildTestTask(dag, task_id, script):
    job = DockerOperator(
        dag=dag,
        task_id=task_id,
        image="lcsc-r-dataflow:latest",
        command=f"Rscript --vanilla /home/mgil/pruebas/{script}",
        mounts=test_mounts,
        working_dir="/home/mgil/pruebas/",
        auto_remove="success",
        env_file="docker_operator.env",
        skip_on_exit_code=99,
        trigger_rule=TriggerRule.NONE_FAILED,
        user=os.getuid(),
        container_name="TEST-"+task_id,
    )
    return job
