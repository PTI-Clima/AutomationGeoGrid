from docker.types import Mount
import os
from lcsc_common.yaml import readYaml
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.utils.trigger_rule import TriggerRule

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')
YAML_PATH="/opt/airflow/libs/data_flow/R"
YAML_TR_PATH="/opt/airflow_rt/libs/data_flow/R"
YAML_FILE="config.yml"

DF_VERSIONS_DIR="/media/data/geogrid/data-old"


def getDfVars():
    ret= ['tmax', 'tmin', 'pr', 'hr', 'hr2', 'inso', 'p', 'p2', 'ssrd', 'ws', 'ws2', 'wmax', 'wd', 'wmaxd']
    if os.path.exists(YAML_PATH+"/"+YAML_FILE):
        data = readYaml(YAML_FILE,YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret

def getDfTrVars():
    ret= ['tmax', 'tmin', 'pr', 'hr', 'hr2', 'inso', 'p', 'p2', 'ssrd', 'ws', 'ws2', 'wmax', 'wd', 'wmaxd']
    if os.path.exists(YAML_PATH+"/"+YAML_FILE):
        data = readYaml(YAML_FILE,YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret


def getDfSrc():
    ret=['NO','QC']
    if os.path.exists(DF_VERSIONS_DIR):
        for d in os.listdir(DF_VERSIONS_DIR):
            dd=DF_VERSIONS_DIR+"/"+d
            if os.path.isdir(dd):
                ret.append(dd)
    return ret

def getDfTrSrc():
    ret=['NO','QC']
    if os.path.exists(DF_VERSIONS_DIR):
        for d in os.listdir(DF_VERSIONS_DIR):
            dd=DF_VERSIONS_DIR+"/"+d
            if os.path.isdir(dd):
                ret.append(dd)
    return ret

tr_mounts=[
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
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/data_flow_rt/python",target="/media/data/geogrid/python", type="bind"),
    Mount(source="/tmp",target="/tmp", type="bind")
    ]

def buildDfTrtask(dag, task_id, conn, conn_s3, cpus=None, var=None):
    if cpus is None:
        cpus = "{{ params.cpus }}"
    if var is None:
        var = "{{ params.var }}"

    job= DockerOperator(
        dag=dag,
        task_id=task_id,
        image="lcsc-r-dataflow:latest",
        command=f"Rscript --vanilla ./R/main.R {var} -c {cpus}",
        #command="env",
        mounts=tr_mounts,
        working_dir="/media/data/geogrid/",
        auto_remove="success",
        environment={"MC_CORES":cpus,
                    "BBDD_HOST":conn.host,
                    "BBDD_PORT":conn.port,
                    "BBDD_USER":conn.login,
                    "BBDD_PASSWORD":conn.password,
                    "BBDD_DB_NAME":conn.schema,
                    "S3_BUCKET":conn_s3.schema,
                    "S3_ENDPOINT":f"{conn_s3.host}:{conn_s3.port}",
                    "S3_ACCESS_KEY_ID":conn_s3.login,
                    "S3_SECRET_ACCESS_KEY":conn_s3.password,
                    "OPENBLAS_NUM_THREADS": "1",
                    "OMP_NUM_THREADS": "1",
                    "MKL_NUM_THREADS": "1",
                    "BLAS_NUM_THREADS": "1"},
        env_file="docker_operator.env",
        # cpus=getCpu(step,steps[step]), # https://www.jottr.org/2022/12/05/avoid-detectcores/
        # mem_limit=getMem(step,steps[step]),
        skip_on_exit_code=99, # mismo codigo que para el BashOperator
        trigger_rule=TriggerRule.NONE_FAILED,
        user=os.getuid(),
        container_name="TR-"+var
    )
    return job
