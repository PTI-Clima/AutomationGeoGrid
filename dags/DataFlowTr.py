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

from lcsc_common.df_helper import getDfTrVars, getDfTrSrc, buildDfTrtask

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



# def getVarData(p_data,field,defVal):
#     if field in p_data:
#         return p_data[field]
#     return defVal

# def getCpu(p_name,p_data):
#     return getVarData(p_data,"cpu",1.0)

# def getMem(p_name,p_data):
#     return getVarData(p_data,"mem","32g")
# def getSlots(p_name,p_data):
#     return getVarData(p_data,"slots",10) #by default 10 slots
# def getCondition(p_name,p_data):
#     return getVarData(p_data,"cond","{{ params.main_process }}")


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
        "cpus": Param(16.0, type="number", title="Number of CPUs"),
        "version": Param(False, type="boolean", title="Create Version" ),
        "version_tag":Param(" ", type="string", title="Version Tag"),
        # trial
    }
) as dag:

    conn = BaseHook.get_connection(conn_id=DEFAULT_CREDENTIALS)
    conn_s3 = BaseHook.get_connection(conn_id=DEFAULT_S3_CREDENTIALS)

    
    job= buildDfTrtask(dag,"data_flow_tr_task",conn,conn_s3)
    

    version = BashOperator(task_id="version_task",
        bash_command="/opt/airflow/dags/lcsc_common/df_backup.sh {{params.version_tag}}",
        env={"DF_VERSION_EXECUTE":"{{ params.version }}"},
        trigger_rule=TriggerRule.ALL_DONE
    )

    job >> version

    fetch = BashOperator(task_id="fetch_data_task",
        bash_command="{{ '/opt/airflow/dags/lcsc_common/df_data.sh'}}",
        env={"DF_SOURCE":"{{ params.src }}"}
    )
    fetch >> job

