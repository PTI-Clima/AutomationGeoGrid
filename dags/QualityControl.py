"""Example DAG demonstrating the usage of the BashOperator."""
from __future__ import annotations

import datetime

import pendulum

from airflow.models.dag import DAG
from airflow.models.param import Param
from airflow.operators.bash import BashOperator
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.operators.empty import EmptyOperator
from airflow.decorators import task

from docker.types import Mount
import os
from lcsc_common.yaml import readYaml

#var = "tmax"
#cores = 3

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')
QC_YAML_PATH="/opt/airflow/libs/data_flow/R"
QC_YAML_FILE="qc_config.yml"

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

def getVars():
    ret= ["termo","pluvio","canmaxpcp","humedad","presion","viento_1","viento_2","viento_3","insolacion","radiacion"]
    if os.path.exists(QC_YAML_PATH+"/"+QC_YAML_FILE):
        data = readYaml(QC_YAML_FILE,QC_YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret

with DAG(
    dag_id="quality_control",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "DESEMON"],
    params={
        "var": Param("termo", type="string", title="Var type to process", enum=getVars()),
        "trial": Param(False, type="boolean", title="Run in trial mode" ),
        "version": Param(True, type="boolean", title="Create Version" ),
        # trial
    }
) as dag:
    job_qc = DockerOperator(
        task_id="qc",
        image="lcsc-r-dataflow:latest",
        command="Rscript --vanilla ./R/qc_main.R {{ '--trial' if params.trial }} {{ params.var }}",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/qualitycontrol/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":REPO_FILES+"/dags"},
        env_file="docker_operator.env"
    )
    
    @task 
    def version(params: dict):
        print (f"Version: {params['version']}")
        
    job_qc >> version()

