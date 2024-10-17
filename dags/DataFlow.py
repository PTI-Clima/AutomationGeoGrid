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

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')
YAML_PATH="/opt/airflow/libs/data_flow/R"
YAML_FILE="config.yml"

mounts=[
    Mount(source=REPO_FILES+"/dags",target="/opt/airflow/dags", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/logs",target="/opt/airflow/logs", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/config",target="/opt/airflow/config", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/plugins",target="/opt/airflow/plugins", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs",target="/opt/airflow/libs", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/data_raw",target="/media/data/geogrid/data_raw", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/data",target="/media/data/geogrid/data", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/out",target="/media/data/geogrid/out", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow",target="/media/data/geogrid/data_flow", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow/R",target="/media/data/geogrid/R", type="bind"),
    Mount(source="/tmp",target="/tmp", type="bind")
    ]

# Steps configuration (names)
steps = {'pp':{'name':"Pre-Procesing",'slots':1},
    'gf':{'name':'Gap Filling','slots':1},
    'hg':{'name':'Homogeneisation','slots':1},
    'cl':{'name':'Climatologies','slots':1},
    'gr':{'name':'Gridding','slots':1},
    'nc':{'name':'Netcdf Export','slots':1},
    'gf_valid':{'name':'Gap Filling Validation','slots':1},
    'gr_valid':{'name':'Gridding Validation','slots':1}
}
# Steps in order
linearSteps=['pp', 'gf', 'hg', 'gr', 'nc']
# Validation Steps (validation:parent)
validations={'gf_valid':'pp', 'gr_valid':'hg','cl':'hg'}

def getVars():
    ret= ['tmax', 'tmin', 'pr', 'hr', 'hr2', 'inso', 'p', 'p2', 'ssrd', 'ws', 'ws2', 'wmax', 'wd', 'wmaxd']
    if os.path.exists(YAML_PATH+"/"+YAML_FILE):
        data = readYaml(YAML_FILE,YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret

with DAG(
    dag_id="data_flow",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "DESEMON"],
    params={
        "var": Param("tmax", type="string", enum=getVars()),
        "trial": Param(False, type="boolean", title="Run in trial mode" ),
        "version": Param(True, type="boolean", title="Create Version" ),
        # trial
    }
) as dag:

    jobs={}

    for step in steps:
        job= DockerOperator(
            task_id=step,
            task_display_name=steps[step]['name'],
            pool_slots=steps[step]['slots'],
            image="lcsc-r-dataflow:latest",
            command="Rscript --vanilla /opt/airflow/libs/data_flow/R/main.R {{ '--trial' if params.trial }} {{ params.var }} -p "+step,
            #command="env",
            mounts=mounts,
            working_dir="/media/data/geogrid/",
            auto_remove="success",
            environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
            env_file="docker_operator.env"
        )
        jobs.update({step:job})
    # job_dataset = EmptyOperator(task_id="dataset")

    for i in range(len(linearSteps)-1):
        jobs[linearSteps[i]]>>jobs[linearSteps[i+1]]

    for validation in validations:
        jobs[validations[validation]]>>jobs[validation]

    @task 
    def version(params: dict):
        print (f"Version: {params['version']}")
        
    jobs[linearSteps[-1]] >> version()

