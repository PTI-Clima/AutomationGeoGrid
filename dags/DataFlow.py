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
    Mount(source=MEDIA_FILES,target="/media/data/geogrid/", type="bind"),
    Mount(source="/tmp",target="/tmp", type="bind")

    ]

with DAG(
    dag_id="data_flow",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "DESEMON"],
    params={
        "var": Param("tmax", type="string")
        # trial
    }
) as dag:
    job_dataset = DockerOperator(
        task_id="dataset",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ params.var }} ds",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_dataset = EmptyOperator(task_id="dataset")

    job_station_selection = DockerOperator(
        task_id="station_selection",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ params.var }} st",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_station_selection =  EmptyOperator(task_id="station_selection")
    
    job_gap_filling = DockerOperator(
        task_id="gap_filling",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ params.var }} gf",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )

    job_gap_filling_validation = DockerOperator(
        task_id="gap_filling_validation",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ params.var }} gf_validation",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )

    # job_gap_filling =  EmptyOperator(task_id="gap_filling")
    
    job_homogenisation = DockerOperator(task_id="homogenisation",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ params.var }} hg",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_homogenisation = EmptyOperator(task_id="homogenisation")
    
    job_climatologies = DockerOperator(task_id="climatologies",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ params.var }} cl",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_climatologies = EmptyOperator(task_id="climatologies")

    job_gridding = DockerOperator(task_id="gridding",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ params.var }} gr",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    '''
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
    #job_gridding = EmptyOperator(task_id="gridding")

    job_validation = DockerOperator(task_id="gridding_validation",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ params.var }} va",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    #job_validation = EmptyOperator(task_id="validation")

    job_dataset >> job_station_selection >> job_gap_filling >> job_homogenisation >> job_climatologies
    job_climatologies >> job_gridding >> job_validation

    job_gap_filling >> job_gap_filling_validation

    job_export = EmptyOperator(task_id="export_ncdf")
    job_backup = EmptyOperator(task_id="backup_rds")
    job_export_bbdd = EmptyOperator(task_id="export_bbdd")
    job_gridding >> job_export
    job_gridding >> job_export_bbdd
    job_gridding >> job_backup

"""
mirar para poner los pasos + exports + backup
https://github.com/lcsc/data_flow/raw/nuevo_flujo/man/figures/diagram-3.jpg
"""
