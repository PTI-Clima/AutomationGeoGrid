import datetime
import pendulum
from airflow.models.dag import DAG
from airflow.hooks.base_hook import BaseHook
from airflow.models.param import Param
from airflow.operators.bash import BashOperator


DEFAULT_REPO= "http://github.com/lcsc/data_flow"
DEFAULT_REPO_BRANCH="dag-scripts"

DEFAULT_CREDENTIALS="git_auth"
OUTPUT_DIR="/opt/airflow/libs/data_flow"

with DAG(
    dag_id="git_lib_update",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "git"],
    params={
        "repo": Param(DEFAULT_REPO, type="string"),
        "branch": Param(DEFAULT_REPO_BRANCH, type="string")
    }
) as dag:



    conn = BaseHook.get_connection(conn_id=DEFAULT_CREDENTIALS)
    login_name = conn.login
    login_password = conn.password
    #print(conn.get_extra())
    bash_task = BashOperator(
        task_id="bash_task",
        bash_command="/opt/airflow/dags/gitUpdate/gitupdate.sh ",
        env={
            "repo": "{{ params.repo }}",
            "out_path": OUTPUT_DIR,
            "user": login_name,
            "password": login_password,
            "branch": "{{ params.branch }}",
        },
    )

