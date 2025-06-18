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

import os
from lcsc_common.yaml import readYaml
from lcsc_common.qc_helper import getQcTrVars,getQcTrMounts,REPO_FILES

from airflow.utils.email import send_email

#var = "tmax"
#cores = 3

mounts = getQcTrMounts()
DEFAULT_CREDENTIALS="bbdd-aemet"
DEFAULT_S3_CREDENTIALS="s3-aemet"

def send_status_email(context):
    task_status = context['task_instance'].current_state()

    subject = f"Airflow Task- {context['task_instance'].task_id}: {task_status}"
    body = f"<html> <head> <body><br>  Hi App Support Team <br> The task <b> {context['task_instance'].task_id} </b> finished with status: <b>{task_status}</b> <br><br> Task execution date: {context['execution_date']} <br> <p>Log URL: {context['task_instance'].log_url} <br> Regards<br> Dev Team </p></body> </head> </html>"
    
    to_email = ["dvilas@eead.csic.es"]  # Replace with the primary recipient email address

    send_email(to=to_email, subject=subject, html_content=body, conn_id="email_cfg")

def send_failure_status_email(context):
    #task_status = context['task_instance'].current_state()
    task_instance = context['task_instance']
    task_status = task_instance.current_state()
    
    subject = f"Airflow Task- {context['task_instance'].task_id}: {task_status}"
    body = f"<html> <head> <body><br>  Hi App Support Team <br> The task <b> {context['task_instance'].task_id} </b> finished with status: <b>{task_status}</b> <br><br> Task execution date: {context['execution_date']} <br> <p>Log URL: {context['task_instance'].log_url}<br><br> NOTE: Kindly resolve the error so as the UPSTREAM tasks can run, until then it's blocked. <br><br> Regards<br> Dev Team</p></body> </head> </html>"
    
    to_email = ["dvilas@csic.es"]  # Replace with the primary recipient email address

    send_email(to=to_email, subject=subject, html_content=body, conn_id="email_cfg")


default_args = {
 #   'on_success_callback': send_status_email,
 #   'on_failure_callback': send_failure_status_email,

}
# https://pawankg.medium.com/enhancing-airflow-task-monitoring-with-email-notifications-869062fb6c60
with DAG(
    dag_id="quality_control_tr",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "DESEMON"],
    params={
        "var": Param("termo", type="string", title="Var type to process", enum=getQcTrVars()),
        "trial": Param(False, type="boolean", title="Run in trial mode" ),
        "version": Param(True, type="boolean", title="Create Version" ),
        "version_tag":Param(" ", type="string", title="Version Tag"),
        # trial
    },
    max_active_runs=5,
    default_args=default_args,
) as dag:

    conn = BaseHook.get_connection(conn_id=DEFAULT_CREDENTIALS)
    conn_s3 = BaseHook.get_connection(conn_id=DEFAULT_S3_CREDENTIALS)
    job_qc = DockerOperator(
        task_id="qc",
        image="lcsc-r-dataflow:latest",
        command="Rscript --vanilla ./R/main.R {{ '--trial' if params.trial }} {{ params.var }}",
        #command="env",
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
        user=os.getuid()
    )
    
    version = BashOperator(task_id="version_task",
        bash_command="/opt/airflow/dags/lcsc_common/qc_backup.sh {{params.version_tag}}",
        env={"QC_VERSION_EXECUTE":"{{ params.version }}"},
        trigger_rule=TriggerRule.ALL_DONE
    )
        
    job_qc >> version

