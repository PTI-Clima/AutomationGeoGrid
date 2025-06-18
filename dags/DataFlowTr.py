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
from airflow.utils.trigger_rule import TriggerRule
from airflow.hooks.base_hook import BaseHook

from lcsc_common.df_helper import getDfTrVars, getDfTrSrc

from docker.types import Mount
import os

from lcsc_common.yaml import readYaml

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')
YAML_PATH="/opt/airflow/libs/data_flow_rt/R"
YAML_FILE="config.yml"
DEFAULT_CREDENTIALS="bbdd-aemet"
DEFAULT_S3_CREDENTIALS="s3-aemet"

mounts=[
    Mount(source=REPO_FILES+"/dags",target="/opt/airflow/dags", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/logs",target="/opt/airflow/logs", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/config",target="/opt/airflow/config", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/plugins",target="/opt/airflow/plugins", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs",target="/opt/airflow/libs", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/data_raw",target="/media/data/geogrid/data_raw", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/data",target="/media/data/geogrid/data", type="bind"),
    Mount(source=MEDIA_FILES+"/geogrid/out",target="/media/data/geogrid/out", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow_rt",target="/media/data/geogrid/data_flow", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow_rt/R",target="/media/data/geogrid/R", type="bind"),
    Mount(source="/tmp",target="/tmp", type="bind")
    ]

def getVarData(p_data,field,defVal):
    if field in p_data:
        return p_data[field]
    return defVal

def getCpu(p_name,p_data):
    return getVarData(p_data,"cpu",1.0)

def getMem(p_name,p_data):
    return getVarData(p_data,"mem","32g")
def getSlots(p_name,p_data):
    return getVarData(p_data,"slots",10) #by default 10 slots
def getCondition(p_name,p_data):
    return getVarData(p_data,"cond","{{ params.main_process }}")

# Steps configuration (names)
steps = {'pp':{'name':"Pre-Procesing",'slots':120,'cpu':16.0,'mem':'64g'}, # open 8 slots
    'gf':{'name':'Gap Filling'},
    'hg':{'name':'Homogeneisation'},
    #'cl':{'name':'Climatologies'},
    'gr':{'name':'Gridding','slots':120,'cpu':16.0,'mem':'64g','cond':'{{ params.gridding }}'},
    'gf_valid':{'name':'Gap Filling Validation','cond':'{{ params.main_process and params.validation }}'},
    'gr_valid':{'name':'Gridding Validation','cond':'{{ params.gridding and params.validation }}'}
}
# Steps in order
linearSteps=['pp', 'gf', 'hg', 'gr']
# Validation Steps (validation:parent)
validations={'gf_valid':'pp', 'gr_valid':'hg',
#'cl':'hg'
}

with DAG(
    dag_id="data_flow_tr",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet"],
    params={
        "src":Param("NO",type="string",enum=getDfTrSrc(),title="Fetch Data"),
        "var": Param("tmax", type="string", enum=getDfTrVars()),
        "trial": Param(False, type="boolean", title="Run in trial mode" ),
        "main_process":Param(True, type="boolean", title="Run Main Process (all but gridding)" ),
        "gridding":Param(True, type="boolean", title="Run Gridding Process" ),
        "validation":Param(True, type="boolean", title="Run Validation Process" ),
        "version": Param(True, type="boolean", title="Create Version" ),
        "version_tag":Param(" ", type="string", title="Version Tag"),
        # trial
    }
) as dag:

    conn = BaseHook.get_connection(conn_id=DEFAULT_CREDENTIALS)
    conn_s3 = BaseHook.get_connection(conn_id=DEFAULT_S3_CREDENTIALS)

    jobs={}

    for step in steps:
        job= DockerOperator(
            task_id=step,
            task_display_name=steps[step]['name'],
            pool_slots=getSlots(step,steps[step]),
            image="lcsc-r-dataflow:latest",
            command="/opt/airflow/dags/lcsc_common/Rscript_cond.sh --vanilla ./R/main.R {{ '--trial' if params.trial }} {{ params.var }} -p "+step+" -c "+str(getCpu(step,steps[step])),
            #command="env",
            mounts=mounts,
            working_dir="/media/data/geogrid/",
            auto_remove="success",
            environment={"DF_EXECUTE":getCondition(step,steps[step]),"MC_CORES":getCpu(step,steps[step]),
                     "BBDD_HOST":conn.host,
                     "BBDD_PORT":conn.port,
                     "BBDD_USER":conn.login,
                     "BBDD_PASSWORD":conn.password,
                     "BBDD_DB_NAME":conn.schema,
                     "S3_BUCKET":conn_s3.schema,
                     "S3_ENDPOINT":f"{conn_s3.host}:{conn_s3.port}",
                     "S3_ACCESS_KEY_ID":conn_s3.login,
                     "S3_SECRET_ACCESS_KEY":conn_s3.password,},
            env_file="docker_operator.env",
            cpus=getCpu(step,steps[step]), # https://www.jottr.org/2022/12/05/avoid-detectcores/
            mem_limit=getMem(step,steps[step]),
            skip_on_exit_code=99, # mismo codigo que para el BashOperator
            trigger_rule=TriggerRule.NONE_FAILED,
            user=os.getuid(),
            container_name="{{ params.var }}-"+step
        )
        jobs.update({step:job})
    # job_dataset = EmptyOperator(task_id="dataset")

    for i in range(len(linearSteps)-1):
        jobs[linearSteps[i]]>>jobs[linearSteps[i+1]]

    version = BashOperator(task_id="version_task",
        bash_command="/opt/airflow/dags/lcsc_common/df_backup.sh {{params.version_tag}}",
        env={"DF_VERSION_EXECUTE":"{{ params.version }}"},
        trigger_rule=TriggerRule.ALL_DONE
    )

    for validation in validations:
        jobs[validations[validation]]>>jobs[validation]
        jobs[validation] >> version

    jobs[linearSteps[-1]] >> version

    fetch = BashOperator(task_id="fetch_data_task",
        bash_command="{{ '/opt/airflow/dags/lcsc_common/df_data.sh'}}",
        env={"DF_SOURCE":"{{ params.src }}"}
    )
    fetch >> jobs[linearSteps[0]]

