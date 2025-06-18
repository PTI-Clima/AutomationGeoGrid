import datetime
import pendulum
from airflow.models.dag import DAG
from airflow.hooks.base_hook import BaseHook
from airflow.models.param import Param
from airflow.operators.bash import BashOperator


DEFAULT_REPO= "https://github.com/lcsc/data_flow"
DEFAULT_REPO_BRANCH="main"
DEFAULT_REPO_BRANCH_RT="real_time"

DEFAULT_REPO_QC= "https://github.com/lcsc/quality_control"
DEFAULT_REPO_BRANCH_QC="main"
DEFAULT_REPO_BRANCH_RT_QC="real_time"

DEFAULT_CREDENTIALS="git_auth"

OUTPUT_DIR="/opt/airflow/libs/data_flow"
OUTPUT_RT_DIR="/opt/airflow/libs/data_flow_rt"
OUTPUT_QC_DIR="/opt/airflow/libs/quality_control"
OUTPUT_RT_QC_DIR="/opt/airflow/libs/quality_control_rt"

with DAG(
    dag_id="git_lib_update",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "git"],
    params={
        "repo": Param(DEFAULT_REPO, type="string"),
        "branch": Param(DEFAULT_REPO_BRANCH, type="string"),
        "branch_rt": Param(DEFAULT_REPO_BRANCH_RT, type="string"),
        "repo_qc": Param(DEFAULT_REPO_QC, type="string"),
        "branch_qc": Param(DEFAULT_REPO_BRANCH_QC, type="string"),
        "branch_rt_qc": Param(DEFAULT_REPO_BRANCH_RT_QC, type="string"),
    }
) as dag:



    conn = BaseHook.get_connection(conn_id=DEFAULT_CREDENTIALS)
    login_name = conn.login
    login_password = conn.password
    #print(conn.get_extra())
    df_task = BashOperator(
        task_id="dataflow_task",
        bash_command="/opt/airflow/dags/gitUpdate/gitupdate.sh ",
        env={
            "repo": "{{ params.repo }}",
            "out_path": OUTPUT_DIR,
            "user": login_name,
            "password": login_password,
            "branch": "{{ params.branch }}",
        },
    )
    df_rt_task = BashOperator(
        task_id="dataflow_rt_task",
        bash_command="/opt/airflow/dags/gitUpdate/gitupdate.sh ",
        env={
            "repo": "{{ params.repo }}",
            "out_path": OUTPUT_RT_DIR,
            "user": login_name,
            "password": login_password,
            "branch": "{{ params.branch_rt }}",
        },
    )
    qc_task = BashOperator(
        task_id="qualitycontrol_task",
        bash_command="/opt/airflow/dags/gitUpdate/gitupdate.sh ",
        env={
            "repo": "{{ params.repo_qc }}",
            "out_path": OUTPUT_QC_DIR,
            "user": login_name,
            "password": login_password,
            "branch": "{{ params.branch_qc }}",
        },
    )
    qc_rt_task = BashOperator(
        task_id="qualitycontrol_RT_task",
        bash_command="/opt/airflow/dags/gitUpdate/gitupdate.sh ",
        env={
            "repo": "{{ params.repo_qc }}",
            "out_path": OUTPUT_RT_QC_DIR,
            "user": login_name,
            "password": login_password,
            "branch": "{{ params.branch_rt_qc }}",
        },
    )
