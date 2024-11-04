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

import os
from lcsc_common.yaml import readYaml
from lcsc_common.qc_helper import getQcVars,getQcMounts,REPO_FILES

#var = "tmax"
#cores = 3

mounts = getQcMounts()

with DAG(
    dag_id="quality_control",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "DESEMON"],
    params={
        "var": Param("termo", type="string", title="Var type to process", enum=getQcVars()),
        "trial": Param(False, type="boolean", title="Run in trial mode" ),
        "version": Param(True, type="boolean", title="Create Version" ),
        "version_tag":Param(" ", type="string", title="Version Tag"),
        # trial
    },
    max_active_runs=5
) as dag:
    job_qc = DockerOperator(
        task_id="qc",
        image="lcsc-r-dataflow:latest",
        command="Rscript --vanilla ./R/main.R {{ '--trial' if params.trial }} {{ params.var }}",
        #command="env",
        mounts=mounts,
        working_dir="/media/data/qualitycontrol/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":REPO_FILES+"/dags"},
        env_file="docker_operator.env",
        user=os.getuid()
    )
    
    version = BashOperator(task_id="version_task",
        bash_command="/opt/airflow/dags/lcsc_common/qc_backup.sh {{params.version_tag}}",
        env={"QC_VERSION_EXECUTE":"{{ params.version }}"},
        trigger_rule=TriggerRule.ALL_DONE
    )
        
    job_qc >> version

