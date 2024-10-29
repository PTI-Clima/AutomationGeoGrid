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
from airflow.operators.trigger_dagrun import TriggerDagRunOperator

from docker.types import Mount
import os

from lcsc_common.yaml import readYaml
from lcsc_common.df_helper import getDfVars


with DAG(
    dag_id="data_flow_all",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet"],
    params={
        "trial": Param(False, type="boolean", title="Run in trial mode" ),
        "version": Param(True, type="boolean", title="Create Version" ),
        "main_process":Param(True, type="boolean", title="Run Main Process (all but gridding)" ),
        "gridding":Param(True, type="boolean", title="Run Gridding Process" ),
        "validation":Param(True, type="boolean", title="Run Validation Process" ),
        # trial
    },
    render_template_as_native_obj=True,
    max_active_runs=1,
    max_active_tasks=3 # max 3 vars at time
) as dag:

    jobs={}


    version = BashOperator(task_id="version_task",
        bash_command="/opt/airflow/dags/lcsc_common/df_backup.sh ",
        env={"DF_VERSION_EXECUTE":"{{ params.version }}"},
        trigger_rule=TriggerRule.ALL_DONE
    )
   
    vars = getDfVars()
    for var in vars:
        job= TriggerDagRunOperator(
            task_id="launch_"+var,
            trigger_dag_id="data_flow",
            trigger_run_id=var+"_{{ run_id }}",
            conf = {
                "var":var, 
                "trial": "{{ params.trial}}",
                "version":False,
                "main_process":"{{ params.main_process}}",
                "gridding":"{{ params.gridding}}",
                "validation":"{{ params.validation}}"
                },
            wait_for_completion=True,
            trigger_rule=TriggerRule.ALL_DONE
        )
        job >> version
        jobs.update({var:job})
    
