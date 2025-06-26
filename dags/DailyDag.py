
from __future__ import annotations

import datetime

import pendulum

from airflow.models.dag import DAG
from airflow.operators.dummy import DummyOperator
from airflow.utils.task_group import TaskGroup
from airflow.hooks.base_hook import BaseHook

from lcsc_common.qc_helper import buildQcTrTask
from lcsc_common.df_helper import buildDfTrtask

DEFAULT_CREDENTIALS="bbdd-aemet"
DEFAULT_S3_CREDENTIALS="s3-aemet"

flows={
    #"termo":["tmax","tmin"],
    "pluvio":["pr",],
    #"humedad":["hr","hr2"],
       }

# grp Humedad tiene que ser despues del Grp termo

with DAG(
    dag_id="tr_full_dag",
    schedule="0 22 * * *",
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet"],

) as dag:
    grps = {}

    conn = BaseHook.get_connection(conn_id=DEFAULT_CREDENTIALS)
    conn_s3 = BaseHook.get_connection(conn_id=DEFAULT_S3_CREDENTIALS)
    for qc_type in flows:
        with TaskGroup(qc_type, tooltip="Daily task of "+qc_type) as grp:
            task_qc = buildQcTrTask(dag,"tr_"+qc_type,conn,conn_s3,trial=False, var=qc_type)

            for qc in flows[qc_type]:
                task_id = f"tr_{qc_type}_{qc}"
                task=buildDfTrtask(dag,task_id,conn,conn_s3, cpus=16, var=qc)
                task_qc >> task
            grps.update({qc_type:grp})

    #grps["termo"] >> grps["humedad"]