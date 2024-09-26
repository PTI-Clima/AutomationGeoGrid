"""Example DAG demonstrating the usage of the BashOperator."""
from __future__ import annotations

import datetime

import pendulum

from airflow.models.dag import DAG
from airflow.models.param import Param
from airflow.operators.bash import BashOperator
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.operators.empty import EmptyOperator

from docker.types import Mount

#var = "tmax"
#cores = 3

with DAG(
    dag_id="data_flow",
    schedule=None,
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    #dagrun_timeout=datetime.timedelta(minutes=60),
    tags=["aemet", "DESEMON"],
    params={
        "var": Param("tmax", type="string"),
        "cores": Param(3, type="integer", minimum=1)
    }
) as dag:
    job_dataset = DockerOperator(
        task_id="dataset",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /dags/dag_dataflow_script/R/dataset.R {{ params.var }} {{ params.cores}}",
        #command="env",
        mounts=[Mount(source="/opt/AirFlow/shared",target="/shared", type="bind"),
                Mount(source="/opt/AirFlow/dags",target="/dags", type="bind"),
                Mount(source="genoma",target="/genoma", type="volume")],
        working_dir="/genoma/aemet-sc/data_flow/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_dataset = EmptyOperator(task_id="dataset")

    job_station_selection = DockerOperator(
        task_id="station_selection",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /dags/dag_dataflow_script/R/station_selection.R {{ params.var }} {{ params.cores}}",
        #command="env",
        mounts=[Mount(source="/opt/AirFlow/shared",target="/shared", type="bind"),
                Mount(source="/opt/AirFlow/dags",target="/dags", type="bind"),
                Mount(source="genoma",target="/genoma", type="volume")],
        working_dir="/genoma/aemet-sc/data_flow/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_station_selection =  EmptyOperator(task_id="station_selection")
    
    job_gap_filling = DockerOperator(
        task_id="gap_filling",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /dags/dag_dataflow_script/R/gap_filling.R {{ params.var }} {{ params.cores}}",
        #command="env",
        mounts=[Mount(source="/opt/AirFlow/shared",target="/shared", type="bind"),
                Mount(source="/opt/AirFlow/dags",target="/dags", type="bind"),
                Mount(source="genoma",target="/genoma", type="volume")],
        working_dir="/genoma/aemet-sc/data_flow/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_gap_filling =  EmptyOperator(task_id="gap_filling")
    
    job_homogenisation = DockerOperator(task_id="homogenisation",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /dags/dag_dataflow_script/R/homogenisation.R {{ params.var }} {{ params.cores}}",
        #command="env",
        mounts=[Mount(source="/opt/AirFlow/shared",target="/shared", type="bind"),
                Mount(source="/opt/AirFlow/dags",target="/dags", type="bind"),
                Mount(source="genoma",target="/genoma", type="volume")],
        working_dir="/genoma/aemet-sc/data_flow/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_homogenisation = EmptyOperator(task_id="homogenisation")
    
    job_climatologies = DockerOperator(task_id="climatologies",
        image="lcsc-r-db:latest",
        command="Rscript --vanilla /dags/dag_dataflow_script/R/climatologies.R {{ params.var }} {{ params.cores}}",
        #command="env",
        mounts=[Mount(source="/opt/AirFlow/shared",target="/shared", type="bind"),
                Mount(source="/opt/AirFlow/dags",target="/dags", type="bind"),
                Mount(source="genoma",target="/genoma", type="volume")],
        working_dir="/genoma/aemet-sc/data_flow/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    # job_climatologies = EmptyOperator(task_id="climatologies")

    job_gridding = DockerOperator(task_id="gridding",
        image="lcsc-r-db:latest",
        #command="Rscript --vanilla /dags/dag_dataflow_script/R/gridding.R {{ params.var }} {{ params.cores}}",
        command="R --vanilla -e 'source(\"/dags/dag_dataflow_script/R/gridding2.R\");' --args {{ params.var }} {{ params.cores}}",
        #command="env",
        mounts=[Mount(source="/opt/AirFlow/shared",target="/shared", type="bind"),
                Mount(source="/opt/AirFlow/dags",target="/dags", type="bind"),
                Mount(source="genoma",target="/genoma", type="volume")],
        working_dir="/genoma/aemet-sc/data_flow/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    '''
    docker run -it --rm \
    -v /opt/AirFlow/shared:/shared \
    -v /opt/AirFlow/dags:/dags \
    -v genoma:/genoma \
    -e DAG_ROOT_PATH="/dags/dag_dataflow_script/" \
    -w /genoma/aemet-sc/data_flow/ \
    --env-file /opt/AirFlow/dags/docker_operator.env \
    lcsc-r-db:latest \
    R --vanilla --verbose -e 'source("/dags/dag_dataflow_script/R/gridding2.R");' --args tmax 3
    

    '''
    #job_gridding = EmptyOperator(task_id="gridding")

    job_validation = DockerOperator(task_id="validation",
        image="lcsc-r-db:latest",
        #command="Rscript --vanilla /dags/dag_dataflow_script/R/gridding.R {{ params.var }} {{ params.cores}}",
        command="R --vanilla -e 'source(\"/dags/dag_dataflow_script/R/validation.R\");' --args {{ params.var }} {{ params.cores}}",
        #command="env",
        mounts=[Mount(source="/opt/AirFlow/shared",target="/shared", type="bind"),
                Mount(source="/opt/AirFlow/dags",target="/dags", type="bind"),
                Mount(source="genoma",target="/genoma", type="volume")],
        working_dir="/genoma/aemet-sc/data_flow/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":"/dags/dag_dataflow_script/"},
        env_file="docker_operator.env"
    )
    #job_validation = EmptyOperator(task_id="validation")

    job_dataset >> job_station_selection >> job_gap_filling >> job_homogenisation >> job_climatologies
    job_climatologies >> job_gridding >> job_validation

