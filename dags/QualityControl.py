"""Example DAG demonstrating the usage of the BashOperator."""
from __future__ import annotations

import datetime

import pendulum

from airflow.models.dag import DAG
from airflow.models.param import Param
from airflow.operators.bash import BashOperator
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.operators.empty import EmptyOperator

from docker.types import Mount
import os

#var = "tmax"
#cores = 3

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')

mounts=[
    Mount(source=REPO_FILES+"/dags",target="/opt/airflow/dags", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/logs",target="/opt/airflow/logs", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/config",target="/opt/airflow/config", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/plugins",target="/opt/airflow/plugins", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs",target="/opt/airflow/libs", type="bind"),
    Mount(source=MEDIA_FILES+"/qualitycontrol/data_raw",target="/media/data/qualitycontrol/data_raw", type="bind"),
    Mount(source=MEDIA_FILES+"/qualitycontrol/data",target="/media/data/qualitycontrol/data", type="bind"),
    Mount(source=MEDIA_FILES+"/qualitycontrol/out",target="/media/data/qualitycontrol/out", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow",target="/media/data/qualitycontrol/data_flow", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow/R",target="/media/data/qualitycontrol/R", type="bind"),
    Mount(source="/tmp",target="/tmp", type="bind")

    ]

with DAG(
    dag_id="quality_control",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "DESEMON"],
    params={
        "var": Param("termo", type="string", title="Var type to process", enum=["termo","pluvio","canmaxpcp","humedad","presion","viento_1","viento_2","viento_3","insolacion","radiacion"]),
        "trial": Param(False, type="boolean", title="Run in trial mode" )
        # trial
    }
) as dag:
    job_dataset = DockerOperator(
        task_id="qc",
        image="lcsc-r-dataflow:latest",
        command="Rscript --vanilla ./R/qc_main.R {{ params.var }}",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/qualitycontrol/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":REPO_FILES+"/dags"},
        env_file="docker_operator.env"
    )
    

    '''
    #docker with default params
    docker run -it --rm \
    -v /opt/AirFlow/shared:/shared \
    -v /opt/AirFlow/dags:/dags \
    -v genoma:/genoma \
    -e DAG_ROOT_PATH="/dags/dag_dataflow_script/" \
    -w /genoma/aemet-sc/data_flow/ \
    --env-file /opt/AirFlow/dags/docker_operator.env \
    lcsc-r-db:latest \
    R --vanilla --verbose -e 'source("/dags/dag_dataflow_script/R/gridding2.R");' --args tmax 3
    '''
    