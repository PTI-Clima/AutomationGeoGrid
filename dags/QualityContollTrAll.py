from __future__ import annotations

import datetime

import pendulum

from airflow.models.dag import DAG
from airflow.models.param import Param
from airflow.operators.bash import BashOperator
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.operators.empty import EmptyOperator
from airflow.decorators import task
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.utils.trigger_rule import TriggerRule
from airflow.hooks.base_hook import BaseHook

from docker.types import Mount
import os
from lcsc_common.yaml import readYaml
from lcsc_common.qc_helper import getQcTrVars,getQcTrMounts,REPO_FILES

mounts=getQcTrMounts()
DEFAULT_CREDENTIALS="bbdd-aemet"
DEFAULT_S3_CREDENTIALS="s3-aemet"

with DAG(
    dag_id="quality_control_tr_all",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "DESEMON"],
    params={
        "trial": Param(False, type="boolean", title="Run in trial mode" ),
        "version": Param(True, type="boolean", title="Create Version" ),
        "version_tag":Param(" ", type="string", title="Version Tag" ),
        # trial
    },
    #render_template_as_native_obj=True,
    max_active_runs=1,
    max_active_tasks=5
) as dag:
    
    conn = BaseHook.get_connection(conn_id=DEFAULT_CREDENTIALS)
    conn_s3 = BaseHook.get_connection(conn_id=DEFAULT_S3_CREDENTIALS)

    job_version = BashOperator(task_id="version_task",
        bash_command="/opt/airflow/dags/lcsc_common/qc_backup.sh {{params.version_tag}}",
        env={"QC_VERSION_EXECUTE":"{{ params.version }}"},
        trigger_rule=TriggerRule.ALL_DONE
    )
    
    
    jobs = {}
    
    vars = getQcTrVars()
    for var in vars:
        # job= TriggerDagRunOperator(
        #     task_id="launch_"+var,
        #     trigger_dag_id="quality_control",
        #     trigger_run_id=var+"_{{ run_id }}",
        #     conf = {"var":var, "trial": "{{ params.trial}}","version":False},
        #     wait_for_completion=True,
        #     trigger_rule=TriggerRule.ALL_DONE
        # )

        job =  DockerOperator(
            task_id="qc_"+var,
            image="lcsc-r-dataflow:latest",
            command="Rscript --vanilla ./R/main.R {{ '--trial' if params.trial }} "+var,
            mounts=mounts,
            working_dir="/media/data/qualitycontrol/",
            auto_remove="success",
            environment={"DAG_ROOT_PATH":REPO_FILES+"/dags",
                     "BBDD_HOST":conn.host,
                     "BBDD_PORT":conn.port,
                     "BBDD_USER":conn.login,
                     "BBDD_PASSWORD":conn.password,
                     "BBDD_DB_NAME":conn.schema,
                     "S3_BUCKET":conn_s3.schema,
                     "S3_ENDPOINT":f"{conn_s3.host}:{conn_s3.port}",
                     "S3_ACCESS_KEY_ID":conn_s3.login,
                     "S3_SECRET_ACCESS_KEY":conn_s3.password,
                     },
            env_file="docker_operator.env",
            trigger_rule=TriggerRule.ALL_DONE,
            user=os.getuid()
        )
        if not (var=='viento_1' or var=='viento_2'):
            job >> job_version
        jobs.update({var:job})
    
    jobs["viento_1"]>>jobs["viento_2"]>>jobs["viento_3"]